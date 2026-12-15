"""why does ST-MEM L12 beat the validation-chosen L8 on CODE-test (3-label macro 0.980 vs 0.969)?
probes as probe.main (train ptb-xl folds 1-8, C by fold 9, refit 1-9); bootstrap = probe.resamples with the CODE-test seed [0, 3],
so replicate b is the same resample as in results/stmem*_boots.npz. writes results/stmem_codetest_reversal.csv.
run: .venv/bin/python -m ecgxval.stmem_reversal"""
import os
import numpy as np, pandas as pd
from .data import ROOT, build_index
from .probe import CS, RESULTS, _excl, auroc, fit_probe, resamples

M3 = ["STach", "IAVB", "RBBB"]
CODE_SEED = [0, 3]  # codetest is the 4th test set in probe.main
emb = lambda n, d: np.load(os.path.join(ROOT, "emb", f"{n}_{d}.npy")).astype(np.float64)
ln = lambda X: (X - X.mean(1, keepdims=True)) / X.std(1, keepdims=True)  # per-sample norm over features, no affine (scaler absorbs it)


def setup():
    pt, co = build_index("ptbxl"), build_index("codetest")
    kp, _ = _excl(pt)
    ko, _ = _excl(co)
    tr, va = (pt.strat_fold <= 8).values & kp, (pt.strat_fold == 9).values & kp
    return pt, co[ko].reset_index(drop=True), ko, tr, va


def scores(Xp, Xc, Yp, tr, va, cs=CS):
    """per label: (codetest decision scores, chosen C)"""
    fits = [fit_probe(Xp, Yp[:, j], tr, va, cs) for j in range(Yp.shape[1])]
    return np.column_stack([m.decision_function(Xc) for m, _, _ in fits]), [c for _, c, _ in fits]


def boot(Y, S, n_boot=1000, rows=None):
    """(n_boot, L) aurocs; rows restricts to a subset after resampling the full set (keeps pairing with the full-set replicates)"""
    out = []
    for idx in resamples(len(Y), None, n_boot, CODE_SEED):
        if rows is not None: idx = idx[rows[idx]]
        out.append([auroc(Y[idx, j], S[idx, j]) for j in range(Y.shape[1])])
    return np.array(out)


def diff_rows(check, Y, Sa, Sb, a, b, rows=None):
    """point estimate and 95% CI of (a minus b) per label and 3-label macro, paired resamples"""
    r = np.ones(len(Y), bool) if rows is None else rows
    pa = np.array([auroc(Y[r, j], Sa[r, j]) for j in range(3)])
    pb = np.array([auroc(Y[r, j], Sb[r, j]) for j in range(3)])
    d = boot(Y, Sa, rows=rows) - boot(Y, Sb, rows=rows)
    out = []
    for lab, j in [*((l, [i]) for i, l in enumerate(M3)), ("MACRO3", [0, 1, 2])]:
        dd = np.nanmean(d[:, j], 1)
        out.append(dict(check=check, label=lab, n=int(r.sum()), n_pos=int(Y[r][:, j].sum()), a=a, b=b, auroc_a=pa[j].mean(), auroc_b=pb[j].mean(),
                        diff=pa[j].mean() - pb[j].mean(), lo=np.nanpercentile(dd, 2.5), hi=np.nanpercentile(dd, 97.5), p_le0=float(np.mean(dd <= 0))))
    return out


def mixed_padding(tr, va, draws=50, frac=538 / 823):
    """controlled test: in ptb-xl fold 10 and shaoxing, a random frac of records gets its -pad7 embedding (zeroed after 7.336 s, as a
    2934-sample code-test record), the rest stays original; probes trained on unmodified ptb-xl. also all-original and all-padded."""
    from .embed import test_rows
    pt, ch = build_index("ptbxl"), build_index("chapman")
    kp, _ = _excl(pt)
    kc, _ = _excl(ch, ch.sha256.duplicated().values)
    sets = {"ptbxl_fold10": (pt, (pt.strat_fold == 10).values & kp, "ptbxl"), "chapman_shaoxing": (ch, (ch.site == "shaoxing").values & kc, "chapman")}
    out = []
    for t in ["L8", "L12"]:
        Xp = emb(f"stmem-{t}", "ptbxl")
        fits = [fit_probe(Xp, pt[l].values, tr, va)[0] for l in M3]
        for name, (df, keep, d) in sets.items():
            sub = {r: k for k, r in enumerate(np.flatnonzero(test_rows(df)))}
            ix = np.flatnonzero(keep)
            Y = df[M3].values[ix]
            So, Sp = (np.column_stack([m.decision_function(X) for m in fits])
                      for X in (emb(f"stmem-{t}", d)[ix], emb(f"stmem-{t}-pad7", d)[[sub[r] for r in ix]]))
            sc = lambda S: np.array([auroc(Y[:, j], S[:, j]) for j in range(3)])
            r = np.random.default_rng(0)  # same draws for both taps
            mix = np.array([sc(np.where((r.random(len(ix)) < frac)[:, None], Sp, So)) for _ in range(draws)])
            for lab, j in [*((l, [i]) for i, l in enumerate(M3)), ("MACRO3", [0, 1, 2])]:
                out.append(dict(check="mixed_padding", test=name, label=lab, a=t, n=len(ix), n_pos=int(Y[:, j].sum()),
                                original=sc(So)[j].mean(), padded=sc(Sp)[j].mean(), mixed=mix[:, j].mean(1).mean(),
                                mixed_lo=np.percentile(mix[:, j].mean(1), 2.5), mixed_hi=np.percentile(mix[:, j].mean(1), 97.5), _mix=mix[:, j].mean(1)))
    # paired L12 - L8 over the same draws
    for name in sets:
        for lab in M3 + ["MACRO3"]:
            g = {q["a"]: q for q in out if q.get("test") == name and q["label"] == lab}
            dd = g["L12"]["_mix"] - g["L8"]["_mix"]
            out.append(dict(check="mixed_padding_diff", test=name, label=lab, a="L12", b="L8", diff=dd.mean(), lo=np.percentile(dd, 2.5), hi=np.percentile(dd, 97.5),
                            orig_diff=g["L12"]["original"] - g["L8"]["original"], pad_diff=g["L12"]["padded"] - g["L8"]["padded"]))
    for q in out: q.pop("_mix", None)
    return out


def input_check(n=200):
    """preprocessed st-mem window of real 2934-sample code-test records vs ptb-xl fold 10 zeroed after 7.336 s as in padcheck:
    signal end inside the 9 s window, size of the near-zero tail after filtering and the global z-score"""
    from .data import load_signal
    from .embed import preprocess_stmem
    co, pt = build_index("codetest"), build_index("ptbxl")
    out = []
    for name, df, ix, cut in (("codetest_2934", co, np.flatnonzero(co.n_samples.values == 2934)[:n], False),
                              ("ptbxl_f10_pad7", pt, np.flatnonzero((pt.strat_fold == 10).values)[:n], True)):
        for i in ix:
            raw = load_signal(df.record[i], fs_out=250)
            if cut: raw[:, round(7.336 * 250):] = 0
            end = np.flatnonzero(raw.any(0))[-1] + 1 - 125  # last nonzero input sample, in window coordinates
            z, _ = preprocess_stmem(raw)
            out.append(dict(check="input", test=name, signal_s=end / 250, zeros_s=(2250 - end) / 250, tail_absmax=np.abs(z[:, end:]).max(),
                            tail_sd=z[:, end:].std(), signal_sd=z[:, :end].std()))
    return pd.DataFrame(out).groupby(["check", "test"], as_index=False).mean().assign(n=n).to_dict("records")


def main():
    pt, co, ko, tr, va = setup()
    Yp, Y = pt[M3].values, co[M3].values.astype(int)
    E = {t: (emb(f"stmem-{t}", "ptbxl"), emb(f"stmem-{t}", "codetest")[ko]) for t in ["L2", "L4", "L6", "L8", "L10", "L12"]}
    S, C = {}, {}
    for t, (Xp, Xc) in E.items():
        S[t], C[t] = scores(Xp, Xc, Yp, tr, va)
    for t, f in (("L12", "stmem"), ("L8", "stmem-L8")):  # same probes and resamples as the existing results
        ref = np.load(os.path.join(RESULTS, f"{f}_ptbxl_to_chapman_boots.npz"))["codetest"][:, [3, 5, 6]]
        assert np.allclose(boot(Y, S[t]), ref), t
    rows = []
    # 1. noise: paired bootstrap L12 - L8, and every tap vs L8
    rows += diff_rows("bootstrap", Y, S["L12"], S["L8"], "L12", "L8")
    for t in ["L2", "L4", "L6", "L10"]:
        rows += diff_rows("layer_profile", Y, S[t], S["L8"], t, "L8")
    # 2. record length
    short = (co.n_samples < 4000).values
    rows += diff_rows("short_7.3s", Y, S["L12"], S["L8"], "L12", "L8", short)
    rows += diff_rows("full_10s", Y, S["L12"], S["L8"], "L12", "L8", ~short)
    # 3. probe C: chosen C, and L8 / L12 codetest auroc at every fixed C
    for t in ["L8", "L12"]:
        for c in CS:
            s, _ = scores(*E[t], Yp, tr, va, cs=[c])
            rows += [dict(check="fixed_C", label=l, a=t, C=c, auroc_a=auroc(Y[:, j], s[:, j])) for j, l in enumerate(M3)]
        rows += [dict(check="chosen_C", label=l, a=t, C=C[t][j]) for j, l in enumerate(M3)]
    # 4. per-sample norm on L8 (L12 tap has the final LayerNorm, L8 does not)
    S["L8ln"], _ = scores(ln(E["L8"][0]), ln(E["L8"][1]), Yp, tr, va)
    rows += diff_rows("L8_layernorm", Y, S["L8ln"], S["L8"], "L8ln", "L8")
    rows += diff_rows("L8_layernorm", Y, S["L12"], S["L8ln"], "L12", "L8ln")
    # 5. score offset between short and long records: shift of negatives' (and positives') mean score, in negative-score sds;
    # stratified auroc = only positive-negative pairs from the same length group
    for t in ["L8", "L12"]:
        for j, l in enumerate(M3):
            s, y = S[t][:, j], Y[:, j]
            sd = s[y == 0].std()
            pairs = lambda P, N: auroc(np.r_[np.ones(P.sum()), np.zeros(N.sum())], np.r_[s[P], s[N]])
            rows.append(dict(check="length_offset", label=l, a=t,
                             neg_shift=(s[(y == 0) & short].mean() - s[(y == 0) & ~short].mean()) / sd,
                             pos_shift=(s[(y == 1) & short].mean() - s[(y == 1) & ~short].mean()) / sd,
                             auc_pos_short_neg_long=pairs((y == 1) & short, (y == 0) & ~short),
                             auc_pos_long_neg_short=pairs((y == 1) & ~short, (y == 0) & short),
                             auc_stratified=np.average([auroc(y[g], s[g]) for g in (short, ~short)],
                                                       weights=[(y[g] == 1).sum() * (y[g] == 0).sum() for g in (short, ~short)]),
                             auroc_a=auroc(y, s)))
    rows += mixed_padding(tr, va)
    rows += input_check()
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(RESULTS, "stmem_codetest_reversal.csv"), index=False)
    with pd.option_context("display.width", 200, "display.max_rows", 500):
        print(df.to_string(float_format=lambda v: f"{v:.4f}"))
    return df


if __name__ == "__main__":
    main()
