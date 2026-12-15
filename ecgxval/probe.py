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
PRETRAIN_NOTE = {
    "ecgfm": "ECG-FM was pretrained, without labels, on PTB-XL, Chapman/Ningbo (via PhysioNet Challenge 2021 data) and MIMIC-IV-ECG, so neither test set is unseen data for this model: the drop reflects label and population shift for the probe, with the encoder already exposed to both sources.",
    "hubert": "HuBERT-ECG (medRxiv 2024.11.14.24317328, v July 2025) was pretrained, without labels, on PTB-XL, Chapman, Ningbo, CODE, CPSC, PTB, Georgia, Hefei, SPH and MIMIC-IV-ECG, so neither test set is unseen data for this model.",
    "stmem": "ST-MEM was pretrained, without labels, on Chapman, Ningbo and CODE-15 and not on PTB-XL: Chapman is seen data and the PTB-XL training and test records are not.",
}
# pretraining overlap, model -> dataset -> seen (datasets not listed in the sources above are shown as not listed)
SEEN = {"ecgfm": {"PTB-XL", "Chapman", "Ningbo", "MIMIC-IV-ECG"},
        "hubert": {"PTB-XL", "Chapman", "Ningbo", "CODE", "MIMIC-IV-ECG"},
        "stmem": {"Chapman", "Ningbo", "CODE"}}


def auroc(y, s):
    """nan when only one class is present"""
    return roc_auc_score(y, s) if 0 < y.sum() < len(y) else np.nan


def fit_probe(X, y, tr, va, cs=CS):
    """-> (scaler + logistic regression fit on tr|va, chosen C, validation auroc at that C)"""
    lr = lambda C: make_pipeline(StandardScaler(), LogisticRegression(alpha=1 / C, solver="lbfgs", max_iter=10000))  # sklearn 1.10: alpha = 1/C
    val = [auroc(y[va], lr(C).fit(X[tr], y[tr]).decision_function(X[va])) for C in cs]
    best = int(np.nanargmax(val)) if np.isfinite(val).any() else len(cs) // 2  # ties: strongest regularisation
    return lr(cs[best]).fit(X[tr | va], y[tr | va]), cs[best], val[best]


def resamples(n, groups=None, n_boot=N_BOOT, seed=SEED):
    """yield n_boot index arrays; depends only on n, groups and seed, so models scored on the same rows with the
    same seed see identical resamples"""
    rng = np.random.default_rng(seed)
    if groups is not None:
        order = np.argsort(groups, kind="stable")
        members = np.split(order, np.unique(np.asarray(groups)[order], return_index=True)[1][1:])
    for _ in range(n_boot):
        yield (rng.integers(n, size=n) if groups is None else
               np.concatenate([members[g] for g in rng.integers(len(members), size=len(members))]))


def boot_aurocs(Y, S, groups=None, n_boot=N_BOOT, seed=SEED):
    """(n_boot, L) aurocs over resampled rows; with groups, whole groups (patients) are drawn.
    all labels share each resample, so label means and differences of means stay paired"""
    out = np.empty((n_boot, Y.shape[1]))
    for b, idx in enumerate(resamples(len(Y), groups, n_boot, seed)):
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
    L += [""] + [x for x in S if x] + [PRETRAIN_NOTE[model.split('-')[0]]] if model.split('-')[0] in PRETRAIN_NOTE else []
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
    np.savez_compressed(out + "_boots.npz", **boots)  # for --compare: replicate b is the same resample for every model
    write_md(df, out + ".md", model, ref, exts, n_warn, dict(excl=excl))
    print(df.drop(columns="model").to_string(index=False, float_format=lambda v: f"{v:.4g}"))
    print(f"rows ptbxl {len(pt)} (train {tr.sum()}, val {va.sum()}, test {te.sum()}), chapman {len(ch)} " + ", ".join(f"{t} {m.sum()}" for t, m in cm.items()))
    print(f"convergence warnings: probes {n_warn}, age+sex {base_warn}")
    print("wrote", out + ".csv", out + ".md")


def compare(models, name="compare", intro=(), last=()):
    """results/compare.{md,csv}: per label and test set auroc side by side, macro (labels scored in all test sets),
    macro drop, and paired model differences in macro auroc (same resample indices: same seed, same rows).
    intro: extra paragraphs after the first; last: models for a short last-layer reference section (macro, drop, paired)"""
    ref = "ptbxl_fold10"
    D = {m: pd.read_csv(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman.csv")) for m in models}
    B = {m: np.load(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman_boots.npz")) for m in models}
    d0 = D[models[0]]
    sets = list(dict.fromkeys(d0.test_set))
    mem = d0[d0.label == "MACRO:all"].members.iloc[0].split(",")
    labels = list(dict.fromkeys(l for l in d0.label if not l.startswith("MACRO")))
    ix = [labels.index(l) for l in mem]
    rows = []
    for m in models:
        for _, r in D[m].iterrows():
            if r.reported:
                rows.append(dict(kind="macro" if r.label.startswith("MACRO") else "label", model=m, label=r.label, test_set=r.test_set,
                                 auroc=r.auroc, lo=r.auroc_lo, hi=r.auroc_hi, drop=r["drop"], drop_lo=r.drop_lo, drop_hi=r.drop_hi))
    pr = lambda x: (x.mean(), *np.percentile(x, [2.5, 97.5]))
    paired = []
    for t in sets:
        for i, a in enumerate(models):
            for b in models[i + 1:]:
                x = B[a][t][:, ix].mean(1) - B[b][t][:, ix].mean(1)
                pt = D[a][(D[a].label == "MACRO:all") & (D[a].test_set == t)].auroc.iloc[0] - D[b][(D[b].label == "MACRO:all") & (D[b].test_set == t)].auroc.iloc[0]
                paired.append(dict(kind="paired", model=f"{a} - {b}", label="MACRO:all", test_set=t, auroc=pt, lo=np.percentile(x, 2.5), hi=np.percentile(x, 97.5)))
    out = pd.DataFrame(rows + paired)
    out.to_csv(os.path.join(RESULTS, name + ".csv"), index=False)

    cell = lambda m, l, t, k="auroc", lo="lo", hi="hi": (lambda q: "n/a" if q.empty or pd.isna(q[k].iloc[0]) else f"{q[k].iloc[0]:.3f} [{q[lo].iloc[0]:.3f}, {q[hi].iloc[0]:.3f}]")(
        out[(out.model == m) & (out.label == l) & (out.test_set == t)])
    H = lambda first: "| " + first + " | " + " | ".join(f"{m} {t}" for t in sets for m in models) + " |\n|---|" + "---|" * (len(sets) * len(models))
    L = ["# Model comparison: PTB-XL -> Chapman linear probes", "",
         f"Models: {', '.join(models)}. Per-model detail in `<model>_ptbxl_to_chapman.md`. AUROC with 95% percentile bootstrap CI (1000 resamples; patients for PTB-XL fold 10, records for Chapman). "
         f"Macro = mean over the {len(mem)} labels scored in all three test sets ({', '.join(mem)}). "
         "Paired differences use identical resample indices for every model (same seed, same rows), so the CI is on the difference of macro AUROCs computed on the same resamples.", "",
         *[x for t in intro for x in (t, "")], "## AUROC per label", "", H("label")]
    for l in labels:
        L.append(f"| {l} | " + " | ".join(cell(m, l, t) for t in sets for m in models) + " |")
    L.append("| **macro** | " + " | ".join(cell(m, "MACRO:all", t) for t in sets for m in models) + " |")
    L += ["", "## Macro drop (external minus PTB-XL fold 10)", "", "| model | " + " | ".join(t for t in sets[1:]) + " |", "|---|" + "---|" * (len(sets) - 1)]
    for m in models:
        L.append(f"| {m} | " + " | ".join(cell(m, "MACRO:all", t, "drop", "drop_lo", "drop_hi") for t in sets[1:]) + " |")
    L += ["", "## Paired difference in macro AUROC", "", "| models | " + " | ".join(sets) + " |", "|---|" + "---|" * len(sets)]
    for p in dict.fromkeys(q["model"] for q in paired):
        L.append(f"| {p} | " + " | ".join(cell(p, "MACRO:all", t) for t in sets) + " |")
    L += ["", "## Pretraining overlap (seen in unlabelled pretraining)", "", "| model | " + " | ".join(ds := ["PTB-XL", "Chapman", "Ningbo", "CODE/CODE-15", "MIMIC-IV-ECG"]) + " |", "|---|" + "---|" * len(ds)]
    key = {"CODE/CODE-15": "CODE"}
    for m in models:
        L.append(f"| {m} | " + " | ".join(("seen" if key.get(d, d) in SEEN[m.split("-")[0]] else "not seen" if m.startswith("stmem") and d == "PTB-XL" else "not listed") for d in ds) + " |")
    L += ["", "not listed = not among the datasets recorded for that model here, not a claim of absence. HuBERT-ECG also saw CPSC, PTB, Georgia, Hefei, SPH. "
          "ST-MEM is the only model that did not see PTB-XL, so its PTB-XL fold-10 number is the only in-distribution figure not on pretraining data.", ""]
    mac = lambda m, t: D[m][(D[m].label == "MACRO:all") & (D[m].test_set == t)].iloc[0]
    S = ["Macro AUROC (" + str(len(mem)) + " labels) on " + sets[0] + ": " + ", ".join(f"{m} {mac(m, sets[0]).auroc:.3f}" for m in models) + "."]
    for t in sets[1:]:
        S.append(f"On {t}: " + ", ".join(f"{m} {mac(m, t).auroc:.3f}" for m in models) + "; macro drop " + ", ".join(f"{m} {mac(m, t)['drop']:+.3f}" for m in models) + ".")
    sig = [f"{q['model']} on {q['test_set']} ({q['auroc']:+.3f} [{q['lo']:+.3f}, {q['hi']:+.3f}])" for q in paired if q["lo"] > 0 or q["hi"] < 0]
    S.append("Paired macro differences whose CI excludes zero: " + ("; ".join(sig) if sig else "none") + ".")
    sp = {m: (D[m][D[m].label.isin(labels) & D[m].reported].set_index(["label", "test_set"]).auroc) for m in models}
    spread = pd.concat(sp, axis=1).dropna()
    spread = (spread.max(axis=1) - spread.min(axis=1)).sort_values(ascending=False)
    S.append("Largest between-model spread in single-label AUROC: " + ", ".join(f"{l} on {t} ({v:.3f})" for (l, t), v in spread.head(3).items()) + ".")
    S.append("The seen/unseen split does not isolate pretraining exposure: models also differ in architecture, size and pretraining corpus, and each probe is trained on PTB-XL.")
    L += S
    if last:
        LD = {m: pd.read_csv(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman.csv")) for m in last}
        LB = {m: np.load(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman_boots.npz")) for m in last}
        M = lambda m, t: LD[m][(LD[m].label == "MACRO:all") & (LD[m].test_set == t)].iloc[0]
        c = lambda r, k="auroc": f"{r[k]:.3f} [{r[k + '_lo']:.3f}, {r[k + '_hi']:.3f}]"
        L += ["", "## Reference: last transformer layer (the original default embeddings)", "",
              "Macro AUROC over the same 8 labels, each model at its final layer, for comparison with the validation-chosen taps above.", "",
              "| model | " + " | ".join(sets) + " |", "|---|" + "---|" * len(sets)]
        L += [f"| {m} | " + " | ".join(c(M(m, t)) for t in sets) + " |" for m in last]
        L += ["", "| model | drop " + " | drop ".join(sets[1:]) + " |", "|---|---|---|"]
        L += [f"| {m} | " + " | ".join(c(M(m, t), "drop") for t in sets[1:]) + " |" for m in last]
        L += ["", "| models | " + " | ".join(sets) + " |", "|---|" + "---|" * len(sets)]
        for i, a in enumerate(last):
            for b in last[i + 1:]:
                xs = [(LB[a][t][:, ix].mean(1) - LB[b][t][:, ix].mean(1)) for t in sets]
                L.append(f"| {a} - {b} | " + " | ".join(f"{M(a, t).auroc - M(b, t).auroc:+.3f} [{np.percentile(x, 2.5):+.3f}, {np.percentile(x, 97.5):+.3f}]" for t, x in zip(sets, xs)) + " |")
    open(os.path.join(RESULTS, name + ".md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def val_macro(m):
    """mean fold-9 validation auroc (best C per label) over the labels in the macro set; no test data involved"""
    d = pd.read_csv(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman.csv"))
    mem = d[d.label == "MACRO:all"].members.iloc[0].split(",")
    return d[(d.test_set == "ptbxl_fold10") & d.label.isin(mem)].val_auroc.mean()


def taps(prefix):
    """probed taps of a model, e.g. hubert -> [hubert-cnn, hubert-L2, ...] in depth order"""
    ts = [f[:-len("_ptbxl_to_chapman.csv")] for f in os.listdir(RESULTS) if f.startswith(prefix + "-") and f.endswith("_ptbxl_to_chapman.csv")]
    return sorted(ts, key=lambda t: -1 if t.endswith("-cnn") or t.endswith("-patch") else int(t.split("-L")[1]))


def chosen(prefix):
    v = {t: val_macro(t) for t in taps(prefix)}
    return max(v, key=v.get), v


def layers_report(prefix):
    """results/{prefix}_layers.{md,csv}: every tap side by side plus the validation-chosen tap"""
    ts = taps(prefix)
    compare(ts, f"{prefix}_layers")
    best, v = chosen(prefix)
    last = ts[-1]
    mac = lambda m, t: pd.read_csv(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman.csv")).query("label == 'MACRO:all' and test_set == @t").iloc[0]
    sets = ["chapman_shaoxing", "chapman_ningbo"]
    para = (f"\nLayer chosen without test data: mean fold-9 validation AUROC over the 8 shared labels is "
            + ", ".join(f"{t[len(prefix) + 1:]} {x:.3f}" for t, x in v.items()) + f", so validation picks {best[len(prefix) + 1:]}. "
            f"Its test numbers: " + ", ".join(f"{mac(best, t).auroc:.3f} {t[8:].capitalize()}" for t in sets) + "; drop " + " / ".join(f"{mac(best, t)['drop']:+.3f}" for t in sets)
            + f". Last layer ({last[len(prefix) + 1:]}): " + ", ".join(f"{mac(last, t).auroc:.3f} {t[8:].capitalize()}" for t in sets) + ".\n")
    open(os.path.join(RESULTS, f"{prefix}_layers.md"), "a").write(para)
    print(para)


def compare_chosen():
    """results/compare.{md,csv}: every model at its validation-chosen tap, last-layer numbers as a reference section"""
    ch = {p: chosen(p) for p in ("ecgfm", "hubert", "stmem")}
    intro = ["Each model is shown at the tap chosen without test data: the tap with the highest mean fold-9 validation AUROC "
             "over the 8 shared labels (`val_auroc` of the ptbxl_fold10 rows, best C per label), taps compared per model in `ecgfm_layers.md`, `hubert_layers.md`, `stmem_layers.md`. "
             "Neither Chapman site was used to choose a layer. Tap names: `<model>-L<k>` is the output of transformer block k (ECG-FM and HuBERT-ECG: 12 post-LN layers; "
             "ST-MEM: 12 pre-norm blocks, final norm applied only at L12). Chosen: " + "; ".join(f"{b} (validation macro {v[b]:.3f})" for b, v in ch.values()) + "."]
    compare([b for b, _ in ch.values()], "compare", intro, last=["ecgfm", "hubert", "stmem"])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--layers"]: layers_report(sys.argv[2])
    elif sys.argv[1:2] == ["--compare-chosen"]: compare_chosen()
    elif sys.argv[1:2] == ["--compare"]: compare(sys.argv[2:])
    elif sys.argv[1:2] == ["--compare-as"]: compare(sys.argv[3:], sys.argv[2])  # --compare-as NAME models...: results/NAME.{md,csv}
    else: main(*sys.argv[1:2])
