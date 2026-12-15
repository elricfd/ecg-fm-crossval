"""probe pipeline on synthetic data. run: .venv/bin/python tests/test_probe.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np, pandas as pd
from ecgxval.probe import MIN_POS, add_drop, macro_agesex, boot_aurocs, demographics, resamples, run_probes

rng = np.random.default_rng(0)
NAMES = ["sep", "rand", "rare"]


def make(n, shift=0.0, rare_pos=None):
    X = rng.normal(size=(n, 20)) + shift
    sep = X[:, 0] + 0.5 * X[:, 1] - 1.5 * shift + 0.1 * rng.normal(size=n) > 0.5
    rare = X[:, 2] - shift > 1.0
    if rare_pos is not None:  # keep only the first rare_pos positives
        rare[np.flatnonzero(rare)[rare_pos:]] = False
    return X, np.column_stack([sep, rng.random(n) < 0.3, rare]).astype(np.uint8)


X, Y = make(4000)
fold = np.arange(len(X)) % 10
tr, va = fold < 8, fold == 8
Xa, Ya = make(2000, rare_pos=MIN_POS - 1)
Xb, Yb = make(3000, shift=0.3)
Xc, Yc = make(2500, shift=0.6)
tests = {"a": (Xa, Ya, np.arange(len(Xa)) // 2), "b": (Xb, Yb, None), "c": (Xc, Yc, None)}
df, boots, n_warn = run_probes(X, Y, tr, va, tests, NAMES, n_boot=200)
out = add_drop(df, boots, "a", ["b", "c"])
r = out.set_index(["label", "test_set"])

assert n_warn == 0, n_warn
assert len(df) == len(NAMES) * len(tests)
for t in tests:
    assert r.auroc["sep", t] > 0.95, r.auroc["sep", t]
    assert abs(r.auroc["rand", t] - 0.5) < 0.06, r.auroc["rand", t]
    assert 0.25 < r.auprc["rand", t] < 0.36  # auprc of a random score sits at prevalence
rep = out[out.reported]
assert (rep.auroc_lo <= rep.auroc).all() and (rep.auroc <= rep.auroc_hi).all() and (rep.auroc_lo < rep.auroc_hi).all()

# under MIN_POS positives: flagged and not scored, counts still there
rare = r.loc[("rare", "a")]
assert not rare.reported and rare.n_pos == MIN_POS - 1 and rare.prevalence == (MIN_POS - 1) / len(Xa)
assert np.isnan([rare.auroc, rare.auroc_lo, rare.auprc]).all() and np.isnan(boots["a"][:, 2]).all()
for t in "bc":
    assert r.reported["rare", t] and r.auroc["rare", t] > 0.95
    assert np.isnan(r["drop"]["rare", t])  # no drop without both sides

# macro and drop cover only labels scored in both (MACRO:b, MACRO:c) or in all (MACRO:all) test sets
both = ["sep", "rand"]
for e in "bc":
    for t in ("a", e):
        assert np.isclose(r.auroc[f"MACRO:{e}", t], np.mean([r.auroc[l, t] for l in both]))
        assert r.auroc_lo[f"MACRO:{e}", t] <= r.auroc[f"MACRO:{e}", t] <= r.auroc_hi[f"MACRO:{e}", t]
    for l in both:
        assert np.isclose(r["drop"][l, e], r.auroc[l, e] - r.auroc[l, "a"])
        assert r.drop_lo[l, e] <= r["drop"][l, e] <= r.drop_hi[l, e]
    k = f"MACRO:{e}"
    assert np.isclose(r["drop"][k, e], r.auroc[k, e] - r.auroc[k, "a"])
    assert r.drop_lo[k, e] <= r["drop"][k, e] <= r.drop_hi[k, e]
assert out[out.label == "MACRO:all"].test_set.tolist() == ["a", "b", "c"]
assert np.isclose(r["drop"]["MACRO:all", "c"], r.auroc["MACRO:all", "c"] - r.auroc["MACRO:all", "a"])
out["agesex_auroc"] = np.where(out.label == "sep", 0.8, 0.6)
out = macro_agesex(out)
assert np.isclose(out[(out.label == "MACRO:b") & (out.test_set == "a")].agesex_auroc.iloc[0], 0.7)

# same seed, same numbers
df2, boots2, _ = run_probes(X, Y, tr, va, tests, NAMES, n_boot=200)
assert df.equals(df2) and all(np.array_equal(boots[t], boots2[t], equal_nan=True) for t in tests)

# group bootstrap draws whole groups: 10 copies of each record widen the interval by about sqrt(10)
y = (rng.random(300) < 0.4).astype(np.uint8)
s = y + rng.normal(size=300)
yy, ss, g = np.repeat(y, 10)[:, None], np.repeat(s, 10)[:, None], np.repeat(np.arange(300), 10)
width = lambda b: np.subtract(*np.percentile(b, [97.5, 2.5]))
wg, wr = width(boot_aurocs(yy, ss, g, 300)), width(boot_aurocs(yy, ss, None, 300))
assert 2.3 < wg / wr < 4.2, wg / wr

# resample indices depend only on n, groups, seed: identical across models; macro differences are then paired
g2 = np.arange(len(Xa)) // 2
assert all(np.array_equal(i, j) for i, j in zip(resamples(len(Xa), g2, 20, [0, 0]), resamples(len(Xa), g2, 20, [0, 0])))
assert not np.array_equal(next(resamples(50, None, 1, [0, 0])), next(resamples(50, None, 1, [0, 1])))
Xm, Ym = make(4000)  # a second 'model': other features, same rows and seed
dfm, bm, _ = run_probes(Xm, Ym, tr, va, {"a": (Xm[:len(Xa)], Ya, g2)}, NAMES, n_boot=50)
dfn, bn, _ = run_probes(Xm * 2 + 1, Ym, tr, va, {"a": (Xm[:len(Xa)] * 2 + 1, Ya, g2)}, NAMES, n_boot=50)
assert np.allclose(bm["a"], bn["a"], equal_nan=True)  # monotone transform of features, same indices -> identical replicates

# missing demographics are filled, known ones kept
D = demographics(pd.DataFrame(dict(age=[50.0, np.nan], sex=["F", None])), 62)
assert D.tolist() == [[50.0, 1.0], [62.0, 0.5]]
print("ok")
