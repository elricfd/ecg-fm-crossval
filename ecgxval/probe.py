"""linear probes on frozen embeddings, ptb-xl -> chapman.
train ptb-xl strat_fold 1-8, pick C per label by fold-9 auroc, refit scaler + probe on folds 1-9,
test on fold 10 (in-distribution) and all of chapman (external).
run: .venv/bin/python -m ecgxval.probe ecgfm"""
import glob, os, sys, warnings
import numpy as np, pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from .data import RAW, ROOT, build_index
from .labels import NAMES

CS = [1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0]
MIN_POS = 20  # fewer positives in a test set: label not scored there
N_BOOT = 1000
SEED = 0
RESULTS = os.path.normpath(os.path.join(ROOT, "..", "results"))
PRETRAIN_NOTE = {"ecgfm": ["ECG-FM was pretrained, without labels, on data that includes PTB-XL and Chapman recordings, so Chapman is not "
                           "unseen data for this model: the drop reflects label and population shift for the probe, with the encoder "
                           "already exposed to both sources."]}


def auroc(y, s):
    """nan when only one class is present"""
    return roc_auc_score(y, s) if 0 < y.sum() < len(y) else np.nan


def fit_probe(X, y, tr, va, cs=CS):
    """-> (scaler + logistic regression fit on tr|va, chosen C, validation auroc at that C)"""
    lr = lambda C: make_pipeline(StandardScaler(), LogisticRegression(alpha=1 / C, solver="lbfgs", max_iter=10000))  # sklearn 1.10: alpha = 1/C
    val = [auroc(y[va], lr(C).fit(X[tr], y[tr]).decision_function(X[va])) for C in cs]
    best = int(np.nanargmax(val)) if np.isfinite(val).any() else len(cs) // 2  # ties: strongest regularisation
    return lr(cs[best]).fit(X[tr | va], y[tr | va]), cs[best], val[best]


def boot_aurocs(Y, S, groups=None, n_boot=N_BOOT, seed=SEED):
    """(n_boot, L) aurocs over resampled rows; with groups, whole groups (patients) are drawn.
    all labels share each resample, so label means and differences of means stay paired"""
    rng = np.random.default_rng(seed)
    n = len(Y)
    if groups is not None:
        order = np.argsort(groups, kind="stable")
        members = np.split(order, np.unique(np.asarray(groups)[order], return_index=True)[1][1:])
    out = np.empty((n_boot, Y.shape[1]))
    for b in range(n_boot):
        idx = (rng.integers(n, size=n) if groups is None else
               np.concatenate([members[g] for g in rng.integers(len(members), size=len(members))]))
        out[b] = [auroc(Y[idx, j], S[idx, j]) for j in range(Y.shape[1])]
    return out


def run_probes(X, Y, tr, va, tests, names, n_boot=N_BOOT, seed=SEED):
    """X (n, d), Y (n, L) 0/1, boolean row masks tr / va; tests = {name: (X, Y, groups or None)}.
    -> (one row per label x test set, {test: (n_boot, L) bootstrap aurocs, nan where not scored},
        number of convergence warnings)"""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        fits = [fit_probe(X, Y[:, j], tr, va) for j in range(len(names))]
    n_warn = sum(issubclass(w.category, ConvergenceWarning) for w in caught)
    for w in caught:
        if not issubclass(w.category, ConvergenceWarning):
            warnings.warn_explicit(w.message, w.category, w.filename, w.lineno)
    rows, boots = [], {}
    for t, (test, (Xt, Yt, groups)) in enumerate(tests.items()):
        S = np.column_stack([m.decision_function(Xt) for m, _, _ in fits])
        ok = Yt.sum(0) >= MIN_POS
        boot = np.full((n_boot, len(names)), np.nan)
        if n_boot and ok.any():
            boot[:, ok] = boot_aurocs(Yt[:, ok], S[:, ok], groups, n_boot, [seed, t])
        for j, name in enumerate(names):
            n_pos = int(Yt[:, j].sum())
            r = dict(label=name, test_set=test, n=len(Yt), n_pos=n_pos, prevalence=n_pos / len(Yt),
                     reported=bool(ok[j]), C=fits[j][1], val_auroc=fits[j][2])
            if ok[j]:
                r.update(auroc=auroc(Yt[:, j], S[:, j]), auprc=average_precision_score(Yt[:, j], S[:, j]))
                if n_boot:
                    r["auroc_lo"], r["auroc_hi"] = np.nanpercentile(boot[:, j], [2.5, 97.5])
            rows.append(r)
        boots[test] = boot
    cols = ["label", "test_set", "n", "n_pos", "prevalence", "reported", "C", "val_auroc", "auroc", "auroc_lo", "auroc_hi", "auprc"]
    return pd.DataFrame(rows).reindex(columns=cols), boots, n_warn


def add_drop(df, boots, ref, ext):
    """per-label drop (ext minus ref) on the ext rows, plus MACRO rows over labels scored in both test sets.
    the two test sets are independent samples, replicate b of one is differenced against replicate b of the other"""
    a, b = (df[df.test_set == t].reset_index(drop=True) for t in (ref, ext))
    both = (a.reported & b.reported).values
    d = boots[ext] - boots[ref]
    b["drop"] = np.where(both, b.auroc - a.auroc, np.nan)
    b.loc[both, ["drop_lo", "drop_hi"]] = np.nanpercentile(d[:, both], [2.5, 97.5], axis=0).T
    macro = []
    for t, part in ((ref, a), (ext, b)):
        m = boots[t][:, both].mean(1)
        macro.append(dict(label="MACRO", test_set=t, n=part.n[0], reported=True,
                          auroc=part.auroc[both].mean(), auroc_lo=np.nanpercentile(m, 2.5), auroc_hi=np.nanpercentile(m, 97.5)))
    dm = d[:, both].mean(1)
    macro[1].update(drop=b["drop"][both].mean(), drop_lo=np.nanpercentile(dm, 2.5), drop_hi=np.nanpercentile(dm, 97.5))
    return pd.concat([a, b, pd.DataFrame(macro)], ignore_index=True).astype({"n_pos": "Int64"})


def demographics(df, age_fill):
    """(n, 2) age, female; missing age -> age_fill, missing sex -> 0.5"""
    return np.column_stack([df.age.fillna(age_fill), df.sex.map({"M": 0.0, "F": 1.0}).fillna(0.5)]).astype(float)


def _ci(r, k="auroc"):
    return "n/a" if pd.isna(r[k]) else f"{r[k]:.3f} [{r[k + '_lo']:.3f}, {r[k + '_hi']:.3f}]"


def _num(v):
    return "n/a" if pd.isna(v) else f"{v:.3f}"


def write_md(df, path, model, ref, ext, n_warn, info):
    a, b = (df[df.test_set == t].set_index("label") for t in (ref, ext))
    labels = [l for l in a.index if l != "MACRO"]
    both = [l for l in labels if a.reported[l] and b.reported[l]]
    L = [f"# {model} linear probes: PTB-XL -> Chapman-Shaoxing/Ningbo", "",
         f"Frozen {model} embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; "
         f"C per label from {CS} by fold-9 AUROC; scaler and probe refit on folds 1-9. Test: PTB-XL fold 10 "
         f"(n={a.n[labels[0]]}, {info['n_test_patients']} patients) and all indexed Chapman records (n={b.n[labels[0]]} of "
         f"{info['n_chapman_headers']} headers on disk). "
         f"95% CI: percentile bootstrap, {N_BOOT} resamples of the test set (patients for PTB-XL; records for Chapman, which has no "
         f"patient ids), probe held fixed. A label is scored on a test set only with at least {MIN_POS} positives there. "
         f"drop = Chapman minus PTB-XL AUROC. age+sex = logistic regression on age and sex alone, same splits. "
         f"Convergence warnings: {n_warn}.", "",
         "| label | C | PTB-XL n_pos (prev) | AUROC [95% CI] | AUPRC | age+sex | Chapman n_pos (prev) | AUROC [95% CI] | AUPRC | age+sex | drop [95% CI] |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for l in labels:
        ra, rb = a.loc[l], b.loc[l]
        L.append(f"| {l} | {ra.C:g} | {ra.n_pos} ({ra.prevalence:.1%}) | {_ci(ra)} | {_num(ra.auprc)} | {_num(ra.agesex_auroc)} | "
                 f"{rb.n_pos} ({rb.prevalence:.1%}) | {_ci(rb)} | {_num(rb.auprc)} | {_num(rb.agesex_auroc)} | {_ci(rb, 'drop')} |")
    ma, mb = a.loc["MACRO"], b.loc["MACRO"]
    L.append(f"| macro ({len(both)} labels) | | | {_ci(ma)} | | {_num(ma.agesex_auroc)} | | {_ci(mb)} | | {_num(mb.agesex_auroc)} | {_ci(mb, 'drop')} |")
    sets = (("PTB-XL fold 10", a), ("Chapman", b))
    drops = b.loc[both, "drop"].sort_values()
    down = [f"{l} ({v:+.3f})" for l, v in drops.items() if v < 0]
    up = [f"{l} ({v:+.3f})" for l, v in drops.items() if v > 0]
    weak = [f"{l} on {name} ({p.auroc[l]:.3f} vs {p.agesex_auroc[l]:.3f})" for name, p in sets for l in labels
            if p.reported[l] and p.auroc[l] <= p.agesex_auroc[l]]
    ratio = (b.prevalence[labels] / a.prevalence[labels]).astype(float)
    far = [f"{l} ({a.prevalence[l]:.1%} vs {b.prevalence[l]:.1%})" for l in labels if not 0.2 <= ratio[l] <= 5]
    skipped = [f"{l} on {name} ({p.n_pos[l]} positives)" for name, p in sets for l in labels if not p.reported[l]]
    (n_sx, af_sx, afl_sx), (n_nb, af_nb, afl_nb) = info["af_by_source"]
    L += ["", "AUPRC depends on prevalence: read it against the prevalence in the same row, not across datasets.", "",
          f"Macro AUROC over the {len(both)} labels scored in both test sets is {_ci(ma)} on PTB-XL fold 10 and {_ci(mb)} on Chapman, "
          f"a difference of {_ci(mb, 'drop')}.",
          f"{len(down)} of {len(both)} labels score lower on Chapman, most for {', '.join(down[:3]) or 'none'}"
          + ("; higher: " + ", ".join(up) + "." if up else "."),
          f"Age and sex alone give macro AUROC {_num(ma.agesex_auroc)} on PTB-XL fold 10 and {_num(mb.agesex_auroc)} on Chapman over the same labels"
          + ("; probe AUROC is not above age+sex AUROC for " + ", ".join(weak) + "." if weak else "; the probe beats them for every scored label."),
          ("Not scored: " + "; ".join(skipped) + ". " if skipped else "")
          + ("Prevalence differs more than fivefold between the test sets for " + ", ".join(far) + "." if far else
             "No label's prevalence differs more than fivefold between the test sets."),
          f"Chapman's Ningbo part (records after JS10646, n={n_nb}) has {af_nb} AF-coded and {afl_nb} AFL-coded records, the Shaoxing part "
          f"(n={n_sx}) {af_sx} and {afl_sx}, so the AF and AFL rows on Chapman are confounded by how the two sources code fibrillation and flutter.",
          *PRETRAIN_NOTE.get(model, [])]
    open(path, "w").write("\n".join(L) + "\n")


def main(model="ecgfm"):
    pt, ch = build_index("ptbxl"), build_index("chapman")
    Xp, Xc = (np.load(os.path.join(ROOT, "emb", f"{model}_{d}.npy")).astype(np.float64) for d in ("ptbxl", "chapman"))
    assert len(Xp) == len(pt) and len(Xc) == len(ch), (Xp.shape, len(pt), Xc.shape, len(ch))
    assert np.isfinite(Xp).all() and np.isfinite(Xc).all(), "non-finite embeddings"
    tr, va, te = (pt.strat_fold <= 8).values, (pt.strat_fold == 9).values, (pt.strat_fold == 10).values
    pid = pt.patient_id.values
    assert not set(pid[tr | va]) & set(pid[te]), "patients shared between folds 1-9 and fold 10"
    assert not set(pid[tr]) & set(pid[va]), "patients shared between folds 1-8 and fold 9"
    Yp, Yc = pt[NAMES].values, ch[NAMES].values
    ref, ext = "ptbxl_fold10", "chapman"
    df, boots, n_warn = run_probes(Xp, Yp, tr, va, {ref: (Xp[te], Yp[te], pid[te]), ext: (Xc, Yc, None)}, NAMES)
    df = add_drop(df, boots, ref, ext)

    # data.py blanks ptb-xl's anonymised age (over 89), so 90 there; chapman gaps get the training median
    Dp, Dc = demographics(pt, 90), demographics(ch, pt.age[tr | va].median())
    base, _, base_warn = run_probes(Dp, Yp, tr, va, {ref: (Dp[te], Yp[te], None), ext: (Dc, Yc, None)}, NAMES, n_boot=0)
    df = df.merge(base[["label", "test_set", "auroc"]].rename(columns={"auroc": "agesex_auroc"}), on=["label", "test_set"], how="left")
    both = df[df.reported & (df.label != "MACRO")].groupby("label").test_set.nunique() == 2
    for t in (ref, ext):
        df.loc[(df.label == "MACRO") & (df.test_set == t), "agesex_auroc"] = \
            df[(df.test_set == t) & df.label.isin(both.index[both])].agesex_auroc.mean()
    df.insert(0, "model", model)

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, f"{model}_ptbxl_to_chapman")
    df.to_csv(out + ".csv", index=False)
    # ecg-arrhythmia = chapman-shaoxing (records up to JS10646) + ningbo
    nb = ch.record.str[-5:].astype(int).values > 10646
    info = dict(n_test_patients=len(set(pid[te])),
                n_chapman_headers=len(glob.glob(os.path.join(RAW, "ecg-arrhythmia", "WFDBRecords", "*", "*", "*.hea"))),
                af_by_source=[(int(m.sum()), int(ch.AF[m].sum()), int(ch.AFL[m].sum())) for m in (~nb, nb)])
    write_md(df, out + ".md", model, ref, ext, n_warn, info)
    print(df.drop(columns="model").to_string(index=False, float_format=lambda v: f"{v:.4g}"))
    print(f"rows ptbxl {len(pt)} (train {tr.sum()}, val {va.sum()}, test {te.sum()}), chapman {len(ch)}; patient overlap 0; embeddings finite")
    print(f"identical embedding rows: ptbxl {len(Xp) - len(np.unique(Xp, axis=0))}, chapman {len(Xc) - len(np.unique(Xc, axis=0))}")
    print(f"chapman missing age {int(ch.age.isna().sum())}, missing sex {int(ch.sex.isna().sum())}")
    print(f"convergence warnings: probes {n_warn}, age+sex {base_warn}")
    print("wrote", out + ".csv", out + ".md")


if __name__ == "__main__":
    main(*sys.argv[1:2])
