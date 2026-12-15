"""linear probes on frozen embeddings, ptb-xl -> chapman.
train ptb-xl strat_fold 1-8, pick C per label by fold-9 auroc, refit scaler + probe on folds 1-9,
test on fold 10 (reference), on chapman's shaoxing and ningbo parts (external) and on code-test (external, 827 tracings, one per
patient, annotated for 5 of the labels: the other labels are NaN there and never scored).
excluded as row masks: chapman byte-identical duplicates (first kept), age under 18 (all datasets); missing age kept.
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
CODE = "codetest"  # test set annotated for a label subset (NaN elsewhere); its macro uses the labels shared by all four sets
SEED = 0
RESULTS = os.path.normpath(os.path.join(ROOT, "..", "results"))
PRETRAIN_NOTE = {
    "ecgfm": "ECG-FM was pretrained, without labels, on PTB-XL, Chapman/Ningbo (via PhysioNet Challenge 2021 data) and MIMIC-IV-ECG, so none of PTB-XL fold 10, Shaoxing and Ningbo is unseen data for this model: the drop reflects label and population shift for the probe, with the encoder already exposed to these sources. CODE-test is not among its pretraining sources.",
    "hubert": "HuBERT-ECG (medRxiv 2024.11.14.24317328, v July 2025) was pretrained, without labels, on PTB-XL, Chapman, Ningbo, CODE, CPSC, PTB, Georgia, Hefei, SPH and MIMIC-IV-ECG, so none of PTB-XL fold 10, Shaoxing and Ningbo is unseen data for this model. It also saw CODE, whose exams date from 2010-2016; CODE-test exams are from April-September 2018 and the patient-level overlap is not documented.",
    "stmem": "ST-MEM was pretrained, without labels, on Chapman, Ningbo and CODE-15 and not on PTB-XL: Chapman is seen data and the PTB-XL training and test records are not. CODE-test exams (April-September 2018) postdate the CODE-15 collection period (2010-2016); patient-level overlap with CODE-15 is not documented.",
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
        unann = np.isnan(Yt.astype(float)).any(0)  # label not annotated in this test set
        ok = (np.nansum(Yt, 0) >= MIN_POS) & ~unann
        boot = np.full((n_boot, len(names)), np.nan)
        if n_boot and ok.any():
            boot[:, ok] = boot_aurocs(Yt[:, ok], S[:, ok], groups, n_boot, [seed, t])
        for j, name in enumerate(names):
            n_pos = np.nan if unann[j] else int(Yt[:, j].sum())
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
    scored in ref and that ext (ref and ext rows), MACRO:all over labels scored in ref and all exts except CODE (when more than one),
    MACRO:all4 over labels scored in ref and all exts including CODE (when CODE is among them)"""
    df = df.copy()
    df[["drop", "drop_lo", "drop_hi"]] = np.nan
    a = df[df.test_set == ref]
    for e in exts:
        ix = df.index[df.test_set == e]
        both = (a.reported.values & df.loc[ix, "reported"].values)
        d = boots[e] - boots[ref]
        df.loc[ix[both], "drop"] = df.loc[ix[both], "auroc"].values - a.auroc.values[both]
        df.loc[ix[both], ["drop_lo", "drop_hi"]] = np.nanpercentile(d[:, both], [2.5, 97.5], axis=0).T
    core = [e for e in exts if e != CODE]
    macro = [r for e in exts for r in _macro(df, boots, ref, [e], f"MACRO:{e}")]
    if len(core) > 1:
        macro += _macro(df, boots, ref, core, "MACRO:all")  # labels scored in ref and every non-CODE ext (the 8-label macro)
    if CODE in exts:
        macro += _macro(df, boots, ref, exts, "MACRO:all4")  # labels scored in ref and every ext including CODE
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


def _n(v):
    return "n/a" if pd.isna(v) else str(int(v))


def write_md(df, path, model, ref, exts, n_warn, info):
    sets = [ref] + list(exts)
    core = [e for e in exts if e != CODE]
    isM = df.label.str.startswith("MACRO")
    T = {t: df[(df.test_set == t) & ~isM].set_index("label") for t in sets}
    M = {t: df[(df.test_set == t) & isM].set_index("label") for t in sets}
    labels = list(T[ref].index)
    mk = [f"MACRO:{e}" for e in core] + (["MACRO:all"] if len(core) > 1 else []) + (["MACRO:all4"] if CODE in exts else [])
    inc = lambda k: [ref] + core if k == "MACRO:all" else sets if k == "MACRO:all4" else [ref, k[6:]]
    mkey = lambda t: "MACRO:all4" if t == CODE else "MACRO:all"
    ex = info["excl"]
    L = [f"# {model} linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)", "",
         f"Frozen {model} embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; "
         f"C per label from {CS} by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: "
         + ", ".join(f"{t} (n={T[t].n.iloc[0]})" for t in sets) + ". "
         f"95% CI: percentile bootstrap, {N_BOOT} resamples (patients for PTB-XL, records for Chapman and CODE-test, which has one exam per patient), probe fixed; drop = external minus "
         f"{ref} AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least {MIN_POS} positives there. "
         f"age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: {n_warn}.", "",
         f"Exclusions (row masks, embeddings untouched): PTB-XL {ex['ptbxl']['n']} records, {ex['ptbxl']['age_lt18']} aged under 18 removed. "
         f"Chapman {ex['chapman']['n']} records, {ex['chapman']['dup']} byte-identical duplicates of an earlier record removed (first kept), "
         f"{ex['chapman']['age_lt18']} aged under 18 removed, {ex['chapman']['removed']} removed in total. "
         f"Records with missing age are kept (PTB-XL {ex['ptbxl']['missing_age']}, anonymised over 89; Chapman {ex['chapman']['missing_age']}); "
         f"age+sex fills them with 90 (PTB-XL) or the training median (Chapman). " + (
             f"CODE-test {ex['codetest']['n']} records, {ex['codetest']['age_lt18']} aged under 18 removed, {ex['codetest']['missing_age']} with missing age. "
             f"CODE-test annotates 5 of the labels; the others are not annotated (n/a), never counted as negative." if CODE in ex else ""), "",
         "| label | " + " | ".join(f"{t} n_pos | AUROC [CI] | age+sex" for t in sets) + " | " + " | ".join(f"drop {e}" for e in exts) + " |",
         "|---|" + "---|" * (3 * len(sets) + len(exts))]
    for l in labels:
        L.append(f"| {l} | " + " | ".join(f"{_n(T[t].n_pos[l])} | {_ci(T[t].loc[l])} | {_num(T[t].agesex_auroc[l])}" for t in sets)
                 + " | " + " | ".join(_ci(T[e].loc[l], "drop") for e in exts) + " |")
    for k in mk:
        name = f"{ref} + Chapman sites" if k == "MACRO:all" else "all four" if k == "MACRO:all4" else f"{ref} + {k[6:]}"
        cells = []
        for t in sets:
            cells += ["", _ci(M[t].loc[k]), _num(M[t].agesex_auroc[k])] if t in inc(k) else ["", "", ""]
        cells += [_ci(M[e].loc[k], "drop") if e in inc(k) else "" for e in exts]
        L.append(f"| macro, {name} ({len(M[ref].members[k].split(','))} labels) | " + " | ".join(cells) + " |")

    A = M[ref].loc["MACRO:all"] if "MACRO:all" in M[ref].index else None
    cs = [ref] + core
    pair = lambda e: M[e].loc[f"MACRO:{e}"]
    wk = lambda e: ", ".join(f"{l} ({T[e]["drop"][l]:+.3f})" for l in T[e]["drop"].dropna().sort_values().index[:3])
    S = []
    S.append(f"Macro AUROC over the {len(A.members.split(','))} labels scored in {', '.join(cs)} is " + ", ".join(f"{_ci(M[t].loc['MACRO:all'])} on {t}" for t in cs)
             + "." if A is not None else "")
    if CODE in exts:
        A4 = M[ref].loc["MACRO:all4"]
        S.append(f"Macro AUROC over the {len(A4.members.split(','))} labels scored in all four test sets ({A4.members}) is " + ", ".join(f"{_ci(M[t].loc['MACRO:all4'])} on {t}" for t in sets) + ".")
    S.append("Macro drop vs " + ref + ": " + "; ".join(f"{e} {_ci(pair(e), 'drop')} over {len(pair(e).members.split(','))} labels" for e in exts) + ".")
    S.append("Largest per-label drops: " + "; ".join(f"{e}: {wk(e)}" for e in exts) + ".")
    if len(core) == 2:
        a, b = core
        both = T[a].auroc.notna() & T[b].auroc.notna()
        gap = (T[a].auroc - T[b].auroc)[both]
        big = [f"{l} ({gap[l]:+.3f}, {a} minus {b})" for l in gap.index if abs(gap[l]) > 0.1]
        S.append("Labels where the two Chapman sites differ by more than 0.1 AUROC: " + (", ".join(big) if big else "none") + ".")
    weak = [f"{l} on {t}" for t in sets for l in labels if T[t].reported[l] and T[t].auroc[l] <= T[t].agesex_auroc[l]]
    S.append("Age and sex alone give macro AUROC " + ", ".join(f"{_num(M[t].agesex_auroc[mkey(t)])} on {t}" for t in sets)
             + " over the same labels (the shared-label macro on " + CODE + ")" * (CODE in exts) + ("; probe AUROC is not above age+sex for " + ", ".join(weak) + "." if weak else "; the probe beats them for every scored label."))
    skipped = [f"{l} on {t} ({_n(T[t].n_pos[l])} positives)" for t in sets for l in labels if not T[t].reported[l] and pd.notna(T[t].n_pos[l])]
    unann = [l for l in labels if pd.isna(T[CODE].n_pos[l])] if CODE in exts else []
    S.append("AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter."
             + (" Not scored (fewer than " + str(MIN_POS) + " positives): " + "; ".join(skipped) + "." if skipped else "")
             + (f" Not annotated in {CODE}: " + ", ".join(unann) + "." if unann else ""))
    L += [""] + [x for x in S if x] + [PRETRAIN_NOTE[model.split('-')[0]]] if model.split('-')[0] in PRETRAIN_NOTE else []
    open(path, "w").write("\n".join(L) + "\n")


def _excl(d, dup=None):
    """row masks for one dataset -> keep mask and per-rule counts; age under 18 out, missing age kept, dup = bool array"""
    young = (d.age < 18).values
    dup = np.zeros(len(d), bool) if dup is None else dup
    return ~(young | dup), dict(n=len(d), dup=int(dup.sum()), age_lt18=int(young.sum()), removed=int((young | dup).sum()),
                                 missing_age=int(d.age.isna().sum()))


def main(model="ecgfm"):
    pt, ch, co = build_index("ptbxl"), build_index("chapman"), build_index(CODE)
    Xp, Xc, Xo = (np.load(os.path.join(ROOT, "emb", f"{model}_{d}.npy")).astype(np.float64) for d in ("ptbxl", "chapman", CODE))
    assert len(Xp) == len(pt) and len(Xc) == len(ch) and len(Xo) == len(co), (Xp.shape, len(pt), Xc.shape, len(ch), Xo.shape, len(co))
    assert np.isfinite(Xp).all() and np.isfinite(Xc).all() and np.isfinite(Xo).all(), "non-finite embeddings"
    kp, ep = _excl(pt)
    kc, ec = _excl(ch, ch.sha256.duplicated().values)  # keep first in index order
    ko, eo = _excl(co)
    excl = dict(ptbxl=ep, chapman=ec, **{CODE: eo})
    for d, e in excl.items():
        print(f"{d}: {e['n']} records, removed {e['removed']} (duplicates {e['dup']}, age<18 {e['age_lt18']}), kept with missing age {e['missing_age']}")
    tr, va, te = ((pt.strat_fold <= 8).values & kp), ((pt.strat_fold == 9).values & kp), ((pt.strat_fold == 10).values & kp)
    pid = pt.patient_id.values
    assert not set(pid[tr | va]) & set(pid[te]), "patients shared between folds 1-9 and fold 10"
    assert not set(pid[tr]) & set(pid[va]), "patients shared between folds 1-8 and fold 9"
    Yp, Yc, Yo = pt[NAMES].values, ch[NAMES].values, co[NAMES].values.astype(float)  # Yo: NaN = label not annotated
    ref = "ptbxl_fold10"
    cm = {f"chapman_{s}": ((ch.site == s).values & kc) for s in ("shaoxing", "ningbo")}
    exts = list(cm) + [CODE]  # CODE last: bootstrap seeds are indexed by position, so the other sets keep their earlier resamples
    tests = lambda Dp_, Dc_, Do_, Ypp, Ycc, Yoo, tp: {ref: (Dp_[te], Ypp[te], tp), **{t: (Dc_[m], Ycc[m], None) for t, m in cm.items()}, CODE: (Do_[ko], Yoo[ko], None)}  # one exam per patient in CODE-test
    df, boots, n_warn = run_probes(Xp, Yp, tr, va, tests(Xp, Xc, Xo, Yp, Yc, Yo, pid[te]), NAMES)
    df = add_drop(df, boots, ref, exts)

    # data.py blanks ptb-xl's anonymised age (over 89), so 90 there; chapman gaps get the training median
    Dp, Dc, Do = demographics(pt, 90), demographics(ch, pt.age[tr | va].median()), demographics(co, pt.age[tr | va].median())
    base, _, base_warn = run_probes(Dp, Yp, tr, va, tests(Dp, Dc, Do, Yp, Yc, Yo, None), NAMES, n_boot=0)
    df = df.merge(base[["label", "test_set", "auroc"]].rename(columns={"auroc": "agesex_auroc"}), on=["label", "test_set"], how="left")
    df = macro_agesex(df)
    df.insert(0, "model", model)

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, f"{model}_ptbxl_to_chapman")
    df.to_csv(out + ".csv", index=False)
    np.savez_compressed(out + "_boots.npz", **boots)  # for --compare: replicate b is the same resample for every model
    write_md(df, out + ".md", model, ref, exts, n_warn, dict(excl=excl))
    print(df.drop(columns="model").to_string(index=False, float_format=lambda v: f"{v:.4g}"))
    print(f"rows ptbxl {len(pt)} (train {tr.sum()}, val {va.sum()}, test {te.sum()}), chapman {len(ch)} " + ", ".join(f"{t} {m.sum()}" for t, m in cm.items()) + f", {CODE} {len(co)} (kept {ko.sum()})")
    print(f"convergence warnings: probes {n_warn}, age+sex {base_warn}")
    print("wrote", out + ".csv", out + ".md")


def _paired(D, B, models, key, tsets, ix):
    """paired model differences in macro auroc (labels ix, macro row `key`) per test set; same resample indices for every model"""
    pr = lambda x: (np.percentile(x, 2.5), np.percentile(x, 97.5))
    mac = lambda m, t: D[m][(D[m].label == key) & (D[m].test_set == t)].auroc.iloc[0]
    return [dict(kind="paired", model=f"{a} - {b}", label=key, test_set=t, auroc=mac(a, t) - mac(b, t),
                 **dict(zip(("lo", "hi"), pr(B[a][t][:, ix].mean(1) - B[b][t][:, ix].mean(1)))))
            for t in tsets for i, a in enumerate(models) for b in models[i + 1:]]


def _tables(out, models, key, tsets, ref, paired):
    """drop table (rows models) and paired-difference table (rows model pairs) for one macro key"""
    cell = lambda m, l, t, k="auroc", lo="lo", hi="hi": (lambda q: "n/a" if q.empty or pd.isna(q[k].iloc[0]) else f"{q[k].iloc[0]:.3f} [{q[lo].iloc[0]:.3f}, {q[hi].iloc[0]:.3f}]")(
        out[(out.model == m) & (out.label == l) & (out.test_set == t)])
    ext = [t for t in tsets if t != ref]
    L = ["Macro drop (external minus PTB-XL fold 10):", "", "| model | " + " | ".join(ext) + " |", "|---|" + "---|" * len(ext)]
    L += [f"| {m} | " + " | ".join(cell(m, key, t, "drop", "drop_lo", "drop_hi") for t in ext) + " |" for m in models]
    L += ["", "Paired difference in macro AUROC:", "", "| models | " + " | ".join(tsets) + " |", "|---|" + "---|" * len(tsets)]
    L += [f"| {p} | " + " | ".join(cell(p, key, t) for t in tsets) + " |" for p in dict.fromkeys(q["model"] for q in paired)]
    return L


def compare(models, name="compare", intro=(), last=()):
    """results/compare.{md,csv}: per label and test set auroc side by side, macro, macro drop, and paired model differences in macro
    auroc (same resample indices: same seed, same rows). two macros when CODE is a test set: MACRO:all over the labels scored in the
    other sets (8) and MACRO:all4 over the labels scored in all sets (CODE annotates 5 labels, MIN_POS leaves 3).
    intro: extra paragraphs after the first; last: models for a short last-layer reference section (macro, drop, paired)"""
    ref = "ptbxl_fold10"
    D = {m: pd.read_csv(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman.csv")) for m in models}
    B = {m: np.load(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman_boots.npz")) for m in models}
    d0 = D[models[0]]
    sets = list(dict.fromkeys(d0.test_set))
    core = [t for t in sets if t != CODE]
    code = CODE in sets
    labels = list(dict.fromkeys(l for l in d0.label if not l.startswith("MACRO")))
    members = lambda d, k: d[d.label == k].members.iloc[0].split(",")
    mem = members(d0, "MACRO:all")
    ix = [labels.index(l) for l in mem]
    mem4 = members(d0, "MACRO:all4") if code else []
    ix4 = [labels.index(l) for l in mem4]
    rows = []
    for m in models:
        for _, r in D[m].iterrows():
            if r.reported and r.label != f"MACRO:{CODE}":
                rows.append(dict(kind="macro" if r.label.startswith("MACRO") else "label", model=m, label=r.label, test_set=r.test_set,
                                 auroc=r.auroc, lo=r.auroc_lo, hi=r.auroc_hi, drop=r["drop"], drop_lo=r.drop_lo, drop_hi=r.drop_hi))
    paired = _paired(D, B, models, "MACRO:all", core, ix)
    paired4 = _paired(D, B, models, "MACRO:all4", sets, ix4) if code else []
    out = pd.DataFrame(rows + paired + paired4)
    out.to_csv(os.path.join(RESULTS, name + ".csv"), index=False)

    cell = lambda m, l, t, k="auroc", lo="lo", hi="hi": (lambda q: "n/a" if q.empty or pd.isna(q[k].iloc[0]) else f"{q[k].iloc[0]:.3f} [{q[lo].iloc[0]:.3f}, {q[hi].iloc[0]:.3f}]")(
        out[(out.model == m) & (out.label == l) & (out.test_set == t)])
    H = lambda first: "| " + first + " | " + " | ".join(f"{m} {t}" for t in sets for m in models) + " |\n|---|" + "---|" * (len(sets) * len(models))
    L = ["# Model comparison: PTB-XL -> Chapman" + (", CODE-test" if code else "") + " linear probes", "",
         f"Models: {', '.join(models)}. Per-model detail in `<model>_ptbxl_to_chapman.md`. AUROC with 95% percentile bootstrap CI (1000 resamples; patients for PTB-XL fold 10, records for Chapman"
         + (" and CODE-test, which has one exam per patient" if code else "") + "). "
         f"Macro = mean over the {len(mem)} labels scored in {', '.join(core)} ({', '.join(mem)})"
         + (f"; a second macro over the {len(mem4)} labels scored in all four test sets ({', '.join(mem4)}), because CODE-test annotates only AF, SB, STach, IAVB and RBBB and AF and SB have fewer than {MIN_POS} positives there" if code else "") + ". "
         "Paired differences use identical resample indices for every model (same seed, same rows), so the CI is on the difference of macro AUROCs computed on the same resamples.", "",
         *[x for t in intro for x in (t, "")]]
    if code:
        c0 = d0[(d0.test_set == CODE) & ~d0.label.str.startswith("MACRO")].set_index("label")
        L += ["CODE-test (Ribeiro et al. 2020, 827 tracings recorded April-September 2018, Zenodo 3765780) is the only test set here that none of the three models saw in pretraining, "
              "as far as the documentation shows: CODE and CODE-15 (ST-MEM, HuBERT-ECG) hold exams from 2010-2016, but patient-level overlap is not documented (see the overlap table). "
              f"Scoring (n = {c0.n.iloc[0]} after removing {827 - c0.n.iloc[0]} aged under 18): " + ", ".join(
                  f"{l} {int(c0.n_pos[l])} positives" + ("" if c0.reported[l] else " (not scored)") for l in c0.index if pd.notna(c0.n_pos[l]))
              + f"; SR, SA, LVH, PVC, PAC are not annotated and left out (not counted as negative).", ""]
    L += ["## AUROC per label", "", H("label")]
    for l in labels:
        L.append(f"| {l} | " + " | ".join(cell(m, l, t) for t in sets for m in models) + " |")
    L.append(f"| **macro ({len(mem)} labels)** | " + " | ".join(cell(m, "MACRO:all", t) for t in sets for m in models) + " |")
    if code:
        L.append(f"| **macro ({len(mem4)} labels shared by all four sets: {', '.join(mem4)})** | " + " | ".join(cell(m, "MACRO:all4", t) for t in sets for m in models) + " |")
    L += ["", f"## Macro over {len(mem)} labels (sets other than CODE-test)" if code else "## Macro", ""] + _tables(out, models, "MACRO:all", core, ref, paired)
    if code:
        L += ["", f"## Macro over the {len(mem4)} labels shared by all four sets", ""] + _tables(out, models, "MACRO:all4", sets, ref, paired4)
    L += ["", "## Pretraining overlap (seen in unlabelled pretraining)", "",
          "| model | " + " | ".join(ds := ["PTB-XL", "Chapman", "Ningbo", "CODE/CODE-15", "MIMIC-IV-ECG"] + (["CODE-test"] if code else [])) + " |", "|---|" + "---|" * len(ds)]
    key = {"CODE/CODE-15": "CODE"}
    for m in models:
        L.append(f"| {m} | " + " | ".join(("not seen*" if d == "CODE-test" else "seen" if key.get(d, d) in SEEN[m.split("-")[0]] else "not seen" if m.startswith("stmem") and d == "PTB-XL" else "not listed") for d in ds) + " |")
    L += ["", "not listed = not among the datasets recorded for that model here, not a claim of absence. HuBERT-ECG also saw CPSC, PTB, Georgia, Hefei, SPH. "
          "ST-MEM is the only model that did not see PTB-XL, so its PTB-XL fold-10 number is the only in-distribution figure not on pretraining data."]
    if code:
        L += ["* CODE-test is not a listed pretraining source of any of the three models. Its exams were recorded April-September 2018; CODE (training and validation of Ribeiro et al.) and CODE-15 cover 2010-2016 "
              "(Ribeiro et al. 2020, Nat Commun 11:1760, Methods: \"the data (for patients above 16 years old) obtained between 2010 and 2016 were used in the training and validation set and, from April to September 2018, in the test set\"; "
              "CODE-15 Zenodo 4916206: \"collected ... in the period between 2010 and 2016\"). No exam is shared by date. Neither paper nor Zenodo record says whether a CODE-test patient also has an earlier exam in CODE or CODE-15: "
              "CODE-test carries no patient ids (only age and sex), so patient-level overlap cannot be checked here. CODE-test is therefore unseen at exam level for all three models, unverified at patient level.", ""]
    else:
        L.append("")
    mac = lambda m, t, k="MACRO:all": D[m][(D[m].label == k) & (D[m].test_set == t)].iloc[0]
    S = ["Macro AUROC (" + str(len(mem)) + " labels) on " + sets[0] + ": " + ", ".join(f"{m} {mac(m, sets[0]).auroc:.3f}" for m in models) + "."]
    for t in core[1:]:
        S.append(f"On {t}: " + ", ".join(f"{m} {mac(m, t).auroc:.3f}" for m in models) + "; macro drop " + ", ".join(f"{m} {mac(m, t)['drop']:+.3f}" for m in models) + ".")
    if code:
        S.append(f"Macro AUROC over the {len(mem4)} shared labels ({', '.join(mem4)}) on " + "; ".join(f"{t}: " + ", ".join(f"{m} {mac(m, t, 'MACRO:all4').auroc:.3f}" for m in models) for t in sets)
                 + "; macro drop on " + CODE + " " + ", ".join(f"{m} {mac(m, CODE, 'MACRO:all4')['drop']:+.3f}" for m in models) + ".")
    sig = [f"{q['model']} on {q['test_set']} ({q['auroc']:+.3f} [{q['lo']:+.3f}, {q['hi']:+.3f}])" for q in paired if q["lo"] > 0 or q["hi"] < 0]
    S.append(f"Paired macro differences over {len(mem)} labels whose CI excludes zero: " + ("; ".join(sig) if sig else "none") + ".")
    if code:
        sig4 = [f"{q['model']} on {q['test_set']} ({q['auroc']:+.3f} [{q['lo']:+.3f}, {q['hi']:+.3f}])" for q in paired4 if q["lo"] > 0 or q["hi"] < 0]
        S.append(f"Paired macro differences over the {len(mem4)} shared labels whose CI excludes zero: " + ("; ".join(sig4) if sig4 else "none") + ".")
    sp = {m: (D[m][D[m].label.isin(labels) & D[m].reported].set_index(["label", "test_set"]).auroc) for m in models}
    spread = pd.concat(sp, axis=1).dropna()
    spread = (spread.max(axis=1) - spread.min(axis=1)).sort_values(ascending=False)
    S.append("Largest between-model spread in single-label AUROC: " + ", ".join(f"{l} on {t} ({v:.3f})" for (l, t), v in spread.head(3).items()) + ".")
    S.append("The seen/unseen split does not isolate pretraining exposure: models also differ in architecture, size and pretraining corpus, and each probe is trained on PTB-XL.")
    L += S
    if last:
        LD = {m: pd.read_csv(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman.csv")) for m in last}
        LB = {m: np.load(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman_boots.npz")) for m in last}
        lcode = all(CODE in set(d.test_set) for d in LD.values())
        M = lambda m, t, k="MACRO:all": LD[m][(LD[m].label == k) & (LD[m].test_set == t)].iloc[0]
        c = lambda r, k="auroc": f"{r[k]:.3f} [{r[k + '_lo']:.3f}, {r[k + '_hi']:.3f}]"
        L += ["", "## Reference: last transformer layer (the original default embeddings)", "",
              f"Macro AUROC over the same {len(mem)} labels, each model at its final layer, for comparison with the validation-chosen taps above.", "",
              "| model | " + " | ".join(core) + " |", "|---|" + "---|" * len(core)]
        L += [f"| {m} | " + " | ".join(c(M(m, t)) for t in core) + " |" for m in last]
        L += ["", "| model | drop " + " | drop ".join(core[1:]) + " |", "|---|---|---|"]
        L += [f"| {m} | " + " | ".join(c(M(m, t), "drop") for t in core[1:]) + " |" for m in last]
        L += ["", "| models | " + " | ".join(core) + " |", "|---|" + "---|" * len(core)]
        p3 = _paired(LD, LB, last, "MACRO:all", core, ix)
        L += [f"| {pm} | " + " | ".join(f"{q['auroc']:+.3f} [{q['lo']:+.3f}, {q['hi']:+.3f}]" for q in p3 if q["model"] == pm) + " |" for pm in dict.fromkeys(q["model"] for q in p3)]
        if code and lcode:
            L += ["", f"Same models over the {len(mem4)} labels shared by all four sets ({', '.join(mem4)}):", "",
                  "| model | " + " | ".join(sets) + " |", "|---|" + "---|" * len(sets)]
            L += [f"| {m} | " + " | ".join(c(M(m, t, "MACRO:all4")) for t in sets) + " |" for m in last]
            L += ["", "| model | drop " + " | drop ".join(sets[1:]) + " |", "|---|" + "---|" * len(sets[1:])]
            L += [f"| {m} | " + " | ".join(c(M(m, t, "MACRO:all4"), "drop") for t in sets[1:]) + " |" for m in last]
            p4 = _paired(LD, LB, last, "MACRO:all4", sets, ix4)
            L += ["", "| models | " + " | ".join(sets) + " |", "|---|" + "---|" * len(sets)]
            L += [f"| {pm} | " + " | ".join(f"{q['auroc']:+.3f} [{q['lo']:+.3f}, {q['hi']:+.3f}]" for q in p4 if q["model"] == pm) + " |" for pm in dict.fromkeys(q["model"] for q in p4)]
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
