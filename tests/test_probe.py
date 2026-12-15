"""probe pipeline on synthetic data. run: .venv/bin/python tests/test_probe.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np, pandas as pd
from ecgxval.probe import MIN_POS, add_drop, boot_aurocs, demographics, run_probes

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
tests = {"a": (Xa, Ya, np.arange(len(Xa)) // 2), "b": (Xb, Yb, None)}
df, boots, n_warn = run_probes(X, Y, tr, va, tests, NAMES, n_boot=200)
out = add_drop(df, boots, "a", "b")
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
assert r.reported["rare", "b"] and r.auroc["rare", "b"] > 0.95
assert np.isnan(r["drop"]["rare", "b"])  # no drop without both sides

# macro and drop cover only labels scored in both test sets
both = ["sep", "rand"]
for t in tests:
    assert np.isclose(r.auroc["MACRO", t], np.mean([r.auroc[l, t] for l in both]))
    assert r.auroc_lo["MACRO", t] <= r.auroc["MACRO", t] <= r.auroc_hi["MACRO", t]
for l in both:
    assert np.isclose(r["drop"][l, "b"], r.auroc[l, "b"] - r.auroc[l, "a"])
    assert r.drop_lo[l, "b"] <= r["drop"][l, "b"] <= r.drop_hi[l, "b"]
assert np.isclose(r["drop"]["MACRO", "b"], r.auroc["MACRO", "b"] - r.auroc["MACRO", "a"])
assert r.drop_lo["MACRO", "b"] <= r["drop"]["MACRO", "b"] <= r.drop_hi["MACRO", "b"]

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

# missing demographics are filled, known ones kept
D = demographics(pd.DataFrame(dict(age=[50.0, np.nan], sex=["F", None])), 62)
assert D.tolist() == [[50.0, 1.0], [62.0, 0.5]]
print("ok")
