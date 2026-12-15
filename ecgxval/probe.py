"""linear probes on frozen embeddings, ptb-xl -> chapman.
train ptb-xl strat_fold 1-8, pick C per label by fold-9 auroc, refit scaler + probe on folds 1-9,
test on fold 10 (reference) and on chapman's shaoxing and ningbo parts (external).
excluded as row masks: chapman byte-identical duplicates (first kept), age under 18 (both datasets); missing age kept.
run: .venv/bin/python -m ecgxval.probe ecgfm"""
import os, sys, warnings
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


def _macro(df, boots, ref, exts, name):
    """macro rows over labels scored in ref and every ext: one row per test set, drop on ext rows (paired bootstrap).
    independent test sets: replicate b of one is differenced against replicate b of the other"""
    sets = [ref] + list(exts)
    R = {t: df[df.test_set == t].reported.values for t in sets}
    ok = np.logical_and.reduce(list(R.values()))
    members = ",".join(df[df.test_set == ref].label[ok])
    rows = []
    for t in sets:
        part = df[df.test_set == t]
        m = boots[t][:, ok].mean(1)
        r = dict(label=name, test_set=t, n=part.n.iloc[0], reported=True, members=members, auroc=part.auroc.values[ok].mean(),
                 auroc_lo=np.nanpercentile(m, 2.5), auroc_hi=np.nanpercentile(m, 97.5))
        if t != ref:
            d = (boots[t] - boots[ref])[:, ok].mean(1)
            r.update(drop=r["auroc"] - rows[0]["auroc"], drop_lo=np.nanpercentile(d, 2.5), drop_hi=np.nanpercentile(d, 97.5))
        rows.append(r)
    return rows


def add_drop(df, boots, ref, exts):
    """per-label drop (ext minus ref) on each ext's rows for labels scored in both, plus macro rows: MACRO:<ext> over labels
    scored in ref and that ext (ref and ext rows), MACRO:all over labels scored in ref and all exts (when more than one)"""
    df = df.copy()
    df[["drop", "drop_lo", "drop_hi"]] = np.nan
    a = df[df.test_set == ref]
    for e in exts:
        ix = df.index[df.test_set == e]
        both = (a.reported.values & df.loc[ix, "reported"].values)
        d = boots[e] - boots[ref]
        df.loc[ix[both], "drop"] = df.loc[ix[both], "auroc"].values - a.auroc.values[both]
        df.loc[ix[both], ["drop_lo", "drop_hi"]] = np.nanpercentile(d[:, both], [2.5, 97.5], axis=0).T
    macro = [r for e in exts for r in _macro(df, boots, ref, [e], f"MACRO:{e}")]
    if len(exts) > 1:
        macro += _macro(df, boots, ref, exts, "MACRO:all")
    return pd.concat([df, pd.DataFrame(macro)], ignore_index=True).astype({"n_pos": "Int64"})


def macro_agesex(df):
    """fill agesex_auroc on macro rows: mean over that row's member labels in the same test set"""
    for i in df.index[df.label.str.startswith("MACRO")]:
        m = df.members[i].split(",")
        df.loc[i, "agesex_auroc"] = df[(df.test_set == df.test_set[i]) & df.label.isin(m)].agesex_auroc.mean()
    return df


def demographics(df, age_fill):
    """(n, 2) age, female; missing age -> age_fill, missing sex -> 0.5"""
    return np.column_stack([df.age.fillna(age_fill), df.sex.map({"M": 0.0, "F": 1.0}).fillna(0.5)]).astype(float)


def _ci(r, k="auroc"):
    return "n/a" if pd.isna(r[k]) else f"{r[k]:.3f} [{r[k + '_lo']:.3f}, {r[k + '_hi']:.3f}]"


def _num(v):
    return "n/a" if pd.isna(v) else f"{v:.3f}"


def write_md(df, path, model, ref, exts, n_warn, info):
    sets = [ref] + list(exts)
    isM = df.label.str.startswith("MACRO")
    T = {t: df[(df.test_set == t) & ~isM].set_index("label") for t in sets}
    M = {t: df[(df.test_set == t) & isM].set_index("label") for t in sets}
    labels = list(T[ref].index)
    mk = [f"MACRO:{e}" for e in exts] + (["MACRO:all"] if len(exts) > 1 else [])
    inc = lambda k: sets if k == "MACRO:all" else [ref, k[6:]]
    ex = info["excl"]
    L = [f"# {model} linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)", "",
         f"Frozen {model} embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; "
         f"C per label from {CS} by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: "
         + ", ".join(f"{t} (n={T[t].n.iloc[0]})" for t in sets) + ". "
         f"95% CI: percentile bootstrap, {N_BOOT} resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus "
         f"{ref} AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least {MIN_POS} positives there. "
         f"age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: {n_warn}.", "",
         f"Exclusions (row masks, embeddings untouched): PTB-XL {ex['ptbxl']['n']} records, {ex['ptbxl']['age_lt18']} aged under 18 removed. "
         f"Chapman {ex['chapman']['n']} records, {ex['chapman']['dup']} byte-identical duplicates of an earlier record removed (first kept), "
         f"{ex['chapman']['age_lt18']} aged under 18 removed, {ex['chapman']['removed']} removed in total. "
         f"Records with missing age are kept (PTB-XL {ex['ptbxl']['missing_age']}, anonymised over 89; Chapman {ex['chapman']['missing_age']}); "
         f"age+sex fills them with 90 (PTB-XL) or the training median (Chapman).", "",
         "| label | " + " | ".join(f"{t} n_pos | AUROC [CI] | age+sex" for t in sets) + " | " + " | ".join(f"drop {e}" for e in exts) + " |",
         "|---|" + "---|" * (3 * len(sets) + len(exts))]
    for l in labels:
        L.append(f"| {l} | " + " | ".join(f"{T[t].n_pos[l]} | {_ci(T[t].loc[l])} | {_num(T[t].agesex_auroc[l])}" for t in sets)
                 + " | " + " | ".join(_ci(T[e].loc[l], "drop") for e in exts) + " |")
    for k in mk:
        name = "all three" if k == "MACRO:all" else f"{ref} + {k[6:]}"
        cells = []
        for t in sets:
            cells += ["", _ci(M[t].loc[k]), _num(M[t].agesex_auroc[k])] if t in inc(k) else ["", "", ""]
        cells += [_ci(M[e].loc[k], "drop") if e in inc(k) else "" for e in exts]
        L.append(f"| macro, {name} ({len(M[ref].members[k].split(','))} labels) | " + " | ".join(cells) + " |")

    A = M[ref].loc["MACRO:all"] if "MACRO:all" in M[ref].index else None
    pair = lambda e: M[e].loc[f"MACRO:{e}"]
    wk = lambda e: ", ".join(f"{l} ({T[e]["drop"][l]:+.3f})" for l in T[e]["drop"].dropna().sort_values().index[:3])
    S = []
    S.append("Macro AUROC over labels scored in all three test sets is " + ", ".join(f"{_ci(M[t].loc['MACRO:all'])} on {t}" for t in sets)
             + "." if A is not None else "")
    S.append("Macro drop vs " + ref + ": " + "; ".join(f"{e} {_ci(pair(e), 'drop')} over {len(pair(e).members.split(','))} labels" for e in exts) + ".")
    S.append("Largest per-label drops: " + "; ".join(f"{e}: {wk(e)}" for e in exts) + ".")
    if len(exts) == 2:
        a, b = exts
        both = T[a].auroc.notna() & T[b].auroc.notna()
        gap = (T[a].auroc - T[b].auroc)[both]
        big = [f"{l} ({gap[l]:+.3f}, {a} minus {b})" for l in gap.index if abs(gap[l]) > 0.1]
        S.append("Labels where the two Chapman sites differ by more than 0.1 AUROC: " + (", ".join(big) if big else "none") + ".")
    weak = [f"{l} on {t}" for t in sets for l in labels if T[t].reported[l] and T[t].auroc[l] <= T[t].agesex_auroc[l]]
    S.append("Age and sex alone give macro AUROC " + ", ".join(f"{_num(M[t].agesex_auroc[mk[-1]])} on {t}" for t in sets)
             + " over the same labels" + ("; probe AUROC is not above age+sex for " + ", ".join(weak) + "." if weak else "; the probe beats them for every scored label."))
    skipped = [f"{l} on {t} ({T[t].n_pos[l]} positives)" for t in sets for l in labels if not T[t].reported[l]]
    S.append("AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter."
             + (" Not scored: " + "; ".join(skipped) + "." if skipped else ""))
    L += [""] + [x for x in S if x] + PRETRAIN_NOTE.get(model, [])
    open(path, "w").write("\n".join(L) + "\n")


def _excl(d, dup=None):
    """row masks for one dataset -> keep mask and per-rule counts; age under 18 out, missing age kept, dup = bool array"""
    young = (d.age < 18).values
    dup = np.zeros(len(d), bool) if dup is None else dup
    return ~(young | dup), dict(n=len(d), dup=int(dup.sum()), age_lt18=int(young.sum()), removed=int((young | dup).sum()),
                                 missing_age=int(d.age.isna().sum()))


def main(model="ecgfm"):
    pt, ch = build_index("ptbxl"), build_index("chapman")
    Xp, Xc = (np.load(os.path.join(ROOT, "emb", f"{model}_{d}.npy")).astype(np.float64) for d in ("ptbxl", "chapman"))
    assert len(Xp) == len(pt) and len(Xc) == len(ch), (Xp.shape, len(pt), Xc.shape, len(ch))
    assert np.isfinite(Xp).all() and np.isfinite(Xc).all(), "non-finite embeddings"
    kp, ep = _excl(pt)
    kc, ec = _excl(ch, ch.sha256.duplicated().values)  # keep first in index order
    excl = dict(ptbxl=ep, chapman=ec)
    for d, e in excl.items():
        print(f"{d}: {e['n']} records, removed {e['removed']} (duplicates {e['dup']}, age<18 {e['age_lt18']}), kept with missing age {e['missing_age']}")
    tr, va, te = ((pt.strat_fold <= 8).values & kp), ((pt.strat_fold == 9).values & kp), ((pt.strat_fold == 10).values & kp)
    pid = pt.patient_id.values
    assert not set(pid[tr | va]) & set(pid[te]), "patients shared between folds 1-9 and fold 10"
    assert not set(pid[tr]) & set(pid[va]), "patients shared between folds 1-8 and fold 9"
    Yp, Yc = pt[NAMES].values, ch[NAMES].values
    ref = "ptbxl_fold10"
    cm = {f"chapman_{s}": ((ch.site == s).values & kc) for s in ("shaoxing", "ningbo")}
    exts = list(cm)
    df, boots, n_warn = run_probes(Xp, Yp, tr, va, {ref: (Xp[te], Yp[te], pid[te]), **{t: (Xc[m], Yc[m], None) for t, m in cm.items()}}, NAMES)
    df = add_drop(df, boots, ref, exts)

    # data.py blanks ptb-xl's anonymised age (over 89), so 90 there; chapman gaps get the training median
    Dp, Dc = demographics(pt, 90), demographics(ch, pt.age[tr | va].median())
    base, _, base_warn = run_probes(Dp, Yp, tr, va, {ref: (Dp[te], Yp[te], None), **{t: (Dc[m], Yc[m], None) for t, m in cm.items()}}, NAMES, n_boot=0)
    df = df.merge(base[["label", "test_set", "auroc"]].rename(columns={"auroc": "agesex_auroc"}), on=["label", "test_set"], how="left")
    df = macro_agesex(df)
    df.insert(0, "model", model)

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, f"{model}_ptbxl_to_chapman")
    df.to_csv(out + ".csv", index=False)
    write_md(df, out + ".md", model, ref, exts, n_warn, dict(excl=excl))
    print(df.drop(columns="model").to_string(index=False, float_format=lambda v: f"{v:.4g}"))
    print(f"rows ptbxl {len(pt)} (train {tr.sum()}, val {va.sum()}, test {te.sum()}), chapman {len(ch)} " + ", ".join(f"{t} {m.sum()}" for t, m in cm.items()))
    print(f"convergence warnings: probes {n_warn}, age+sex {base_warn}")
    print("wrote", out + ".csv", out + ".md")


if __name__ == "__main__":
    main(*sys.argv[1:2])
