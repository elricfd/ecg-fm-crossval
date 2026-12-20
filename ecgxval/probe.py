"""linear probes on frozen embeddings, ptb-xl -> chapman.
train ptb-xl strat_fold 1-8, pick C per label by fold-9 auroc, refit scaler + probe on folds 1-9,
test on fold 10 (reference), on chapman's shaoxing and ningbo parts (external) and on code-test (external, 827 tracings, one per
patient, annotated for 5 of the labels: the other labels are NaN there and never scored).
excluded as row masks: chapman byte-identical duplicates (first kept), age under 18 (all datasets); missing age kept.
run: .venv/bin/python -m ecgxval.probe ecgfm"""
import os, re, sys, warnings
import numpy as np, pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from .data import ROOT, build_index
from .labels import NAMES

CS = [1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0]
MIN_POS = 20  # fewer positives in a test set: label not scored there
N_BOOT = 1000
CODE = "codetest"  # test set annotated for a label subset (NaN elsewhere); its macro uses the labels shared by all four sets
SEED = 0
RESULTS = os.path.normpath(os.path.join(ROOT, "..", "results"))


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


def emb(name, dataset):
    return np.load(os.path.join(ROOT, "emb", f"{name}_{dataset}.npy")).astype(np.float64)


def _ci(r, k="auroc"):
    return "n/a" if pd.isna(r[k]) else f"{r[k]:.3f} [{r[k + '_lo']:.3f}, {r[k + '_hi']:.3f}]"


def _cell(out, m, l, t, k="auroc", lo="lo", hi="hi"):
    q = out[(out.model == m) & (out.label == l) & (out.test_set == t)]
    return "n/a" if q.empty or pd.isna(q[k].iloc[0]) else f"{q[k].iloc[0]:.3f} [{q[lo].iloc[0]:.3f}, {q[hi].iloc[0]:.3f}]"


def _pm(q):
    return f"{q['auroc']:+.3f} [{q['lo']:+.3f}, {q['hi']:+.3f}]"


def _hdr(first, cols):
    return [f"| {first} | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]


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
    ex = info["excl"]
    pt, ch = ex["ptbxl"], ex["chapman"]
    L = [f"# {model} linear probes", "",
         f"AUROC with 95% intervals from {N_BOOT:,} bootstrap samples. Drop is external AUROC minus PTB-XL fold 10. "
         f"The baseline uses age and sex. Each label needs {MIN_POS} positives per test set.", "",
         "Test sample (" + ", ".join(f"{t} {T[t].n.iloc[0]:,}" for t in sets) + "). "
         + (f"The probes produced {n_warn} convergence warnings." if n_warn else "All probes fitted without convergence warnings."), "",
         f"PTB-XL excluded {pt['age_lt18']} minors from {pt['n']:,} records. Chapman excluded {ch['removed']:,} of {ch['n']:,} "
         f"({ch['dup']} duplicates and {ch['age_lt18']:,} minors, with overlap). "
         f"The analysis kept records with missing ages ({pt['missing_age']} in PTB-XL and {ch['missing_age']} in Chapman).", ""]
    if CODE in ex:
        co = ex[CODE]
        L += [f"CODE-test excluded {co['age_lt18']} minors from {co['n']} records. Age was missing for {co['missing_age']} records. "
              "Unannotated labels count as missing.", ""]
    L += [f"[Data]({model}_ptbxl_to_chapman.csv) · [Methods](../FINDINGS.md#probe-training-and-test-sets) · "
          "[Pretraining](../FINDINGS.md#pretraining-overlap)", "",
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

    if CODE in exts:
        shared = M[ref].loc["MACRO:all4"].members.split(",")
        L += ["", "The four-dataset comparison averages AUROC over " + ", ".join(shared) + "."]
    open(path, "w").write("\n".join(L) + "\n")


def _excl(d, dup=None):
    """row masks for one dataset -> keep mask and per-rule counts; age under 18 out, missing age kept, dup = bool array"""
    young = (d.age < 18).values
    dup = np.zeros(len(d), bool) if dup is None else dup
    return ~(young | dup), dict(n=len(d), dup=int(dup.sum()), age_lt18=int(young.sum()), removed=int((young | dup).sum()),
                                 missing_age=int(d.age.isna().sum()))


def main(model="ecgfm"):
    pt, ch, co = build_index("ptbxl"), build_index("chapman"), build_index(CODE)
    Xp, Xc, Xo = (emb(model, d) for d in ("ptbxl", "chapman", CODE))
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
    tests = lambda P, C, O, g: {ref: (P[te], Yp[te], g), **{t: (C[m], Yc[m], None) for t, m in cm.items()}, CODE: (O[ko], Yo[ko], None)}  # one exam per patient in CODE-test
    df, boots, n_warn = run_probes(Xp, Yp, tr, va, tests(Xp, Xc, Xo, pid[te]), NAMES)
    df = add_drop(df, boots, ref, exts)

    # data.py blanks ptb-xl's anonymised age (over 89), so 90 there; chapman gaps get the training median
    Dp, Dc, Do = demographics(pt, 90), demographics(ch, pt.age[tr | va].median()), demographics(co, pt.age[tr | va].median())
    base, _, base_warn = run_probes(Dp, Yp, tr, va, tests(Dp, Dc, Do, None), NAMES, n_boot=0)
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
    ext = [t for t in tsets if t != ref]
    L = ["Change from PTB-XL fold 10", "", *_hdr("model", ext)]
    L += [f"| {m} | " + " | ".join(_cell(out, m, key, t, "drop", "drop_lo", "drop_hi") for t in ext) + " |" for m in models]
    L += ["", "Paired differences in macro AUROC", "", *_hdr("models", tsets)]
    L += [f"| {p} | " + " | ".join(_cell(out, p, key, t) for t in tsets) + " |" for p in dict.fromkeys(q["model"] for q in paired)]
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

    cell = lambda *a: _cell(out, *a)
    columns = [f"{m} {t}" for t in sets for m in models]
    L = [f"# {name.removesuffix('_layers')} layer comparison" if name.endswith("_layers") else "# Linear probe comparison", "",
         *[x for t in intro for x in (t, "")],
         f"AUROC and 95% intervals use {N_BOOT:,} bootstrap samples. Model differences use the same draws. "
         f"The {len(mem)} shared labels across PTB-XL and both Chapman sites are {', '.join(mem)}.", ""]
    if code:
        L += [f"The four-dataset comparison averages AUROC over {', '.join(mem4)}. Other CODE-test labels lack annotations or have fewer than {MIN_POS} positives.", ""]
    L += [f"[Data]({name}.csv) · [Methods](../FINDINGS.md#probe-training-and-test-sets) · "
          "[Pretraining](../FINDINGS.md#pretraining-overlap)", ""]
    L += ["## AUROC per label", "", *_hdr("label", columns)]
    for l in labels:
        L.append(f"| {l} | " + " | ".join(cell(m, l, t) for t in sets for m in models) + " |")
    L.append(f"| macro ({len(mem)} labels) | " + " | ".join(cell(m, "MACRO:all", t) for t in sets for m in models) + " |")
    if code:
        L.append(f"| macro ({len(mem4)} labels shared by all four sets: {', '.join(mem4)}) | " + " | ".join(cell(m, "MACRO:all4", t) for t in sets for m in models) + " |")
    L += ["", f"## Macro over {len(mem)} labels (sets other than CODE-test)" if code else "## Macro", ""] + _tables(out, models, "MACRO:all", core, ref, paired)
    if code:
        L += ["", f"## Macro over the {len(mem4)} labels shared by all four sets", ""] + _tables(out, models, "MACRO:all4", sets, ref, paired4)
    sp = {m: D[m][D[m].label.isin(labels) & D[m].reported].set_index(["label", "test_set"]).auroc for m in models}
    scores = pd.concat(sp, axis=1).dropna()
    spread = (scores.max(axis=1) - scores.min(axis=1)).nlargest(3)
    L += ["", "The largest AUROC ranges were " + ", ".join(f"{l} on {t} ({v:.3f})" for (l, t), v in spread.items()) + "."]
    if last:
        LD = {m: pd.read_csv(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman.csv")) for m in last}
        LB = {m: np.load(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman_boots.npz")) for m in last}
        lcode = all(CODE in set(d.test_set) for d in LD.values())
        M = lambda m, t, k: LD[m][(LD[m].label == k) & (LD[m].test_set == t)].iloc[0]
        blocks = [("MACRO:all", core, ix, f"Macro AUROC over the same {len(mem)} labels, each model at its final layer, for comparison with the validation-chosen taps above.")]
        if code and lcode:
            blocks.append(("MACRO:all4", sets, ix4, f"Same models over the {len(mem4)} labels shared by all four sets ({', '.join(mem4)}):"))
        L += ["", "## Last transformer layer"]
        for k, ts, kix, head in blocks:
            L += ["", head, "", *_hdr("model", ts)] + [f"| {m} | " + " | ".join(_ci(M(m, t, k)) for t in ts) + " |" for m in last]
            L += ["", *_hdr("model", [f"drop {t}" for t in ts[1:]])] + [f"| {m} | " + " | ".join(_ci(M(m, t, k), "drop") for t in ts[1:]) + " |" for m in last]
            p = _paired(LD, LB, last, k, ts, kix)
            L += ["", *_hdr("models", ts)] + [f"| {pm} | " + " | ".join(_pm(q) for q in p if q["model"] == pm) + " |" for pm in dict.fromkeys(q["model"] for q in p)]
    open(os.path.join(RESULTS, name + ".md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def val_macro(m):
    """mean fold-9 validation auroc (best C per label) over the labels in the macro set; no test data involved"""
    d = pd.read_csv(os.path.join(RESULTS, f"{m}_ptbxl_to_chapman.csv"))
    mem = d[d.label == "MACRO:all"].members.iloc[0].split(",")
    return d[(d.test_set == "ptbxl_fold10") & d.label.isin(mem)].val_auroc.mean()


def taps(prefix):
    """probed taps of a model, e.g. hubert -> [hubert-cnn, hubert-L2, ...] in depth order; -w5 / -pad7 variants left out"""
    ms = [re.fullmatch(rf"{prefix}-(cnn|patch|L(\d+))_ptbxl_to_chapman\.csv", f) for f in os.listdir(RESULTS)]
    return [m[0][:-len("_ptbxl_to_chapman.csv")] for m in sorted(filter(None, ms), key=lambda m: int(m[2] or -1))]


def chosen(prefix):
    v = {t: val_macro(t) for t in taps(prefix)}
    return max(v, key=v.get), v


def layers_report(prefix):
    """results/{prefix}_layers.{md,csv}: every tap side by side plus the validation-chosen tap"""
    ts = taps(prefix)
    compare(ts, f"{prefix}_layers")
    best, v = chosen(prefix)
    para = (f"\n{best} had the highest mean AUROC on PTB-XL fold 9. Scores by layer were "
            + ", ".join(f"{t[len(prefix) + 1:]} {x:.3f}" for t, x in v.items()) + ".\n")
    open(os.path.join(RESULTS, f"{prefix}_layers.md"), "a").write(para)
    print(para)


def compare_chosen():
    """results/compare.{md,csv}: every model at its validation-chosen tap, last-layer numbers as a reference section"""
    ch = {p: chosen(p) for p in ("ecgfm", "hubert", "stmem")}
    intro = ["PTB-XL fold 9 determined the layer for each model. Mean validation AUROC was "
             + ", ".join(f"[{b}]({p}_layers.md) {v[b]:.3f}" for p, (b, v) in ch.items()) + "."]
    compare([b for b, _ in ch.values()], "compare", intro, last=["ecgfm", "hubert", "stmem"])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--layers"]: layers_report(sys.argv[2])
    elif sys.argv[1:2] == ["--compare-chosen"]: compare_chosen()
    elif sys.argv[1:2] == ["--compare"]: compare(sys.argv[2:])
    elif sys.argv[1:2] == ["--compare-as"]: compare(sys.argv[3:], sys.argv[2])  # --compare-as NAME models...: results/NAME.{md,csv}
    else: main(*sys.argv[1:2])
