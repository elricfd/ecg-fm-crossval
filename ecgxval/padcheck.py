"""padding check. A: probes trained on the standard training embeddings score original vs zero-padded (after 7.336 s) test embeddings
of ptb-xl fold 10 and chapman shaoxing (made with embed --pad-after 7.336 --subset). B: summary of the first-5-s-window runs (embed
--first-window-only, then probe on the -w5 model names). writes results/padding_check.csv and the tables of padding_check.md.
run: .venv/bin/python -m ecgxval.padcheck"""
import os
import numpy as np, pandas as pd
from .data import build_index, test_rows
from .probe import RESULTS, _excl, auroc, emb, fit_probe, resamples

TAPS = {"ecgfm": (12, 6), "hubert": (12, 4), "stmem": (12, 8)}  # last layer, validation-chosen
LABELS = ["AF_AFL", "SR", "SB", "STach", "IAVB", "RBBB", "PVC", "PAC"]  # the 8 shared labels
M3 = ["STach", "IAVB", "RBBB"]


def score(S, Y, idx):
    return np.array([auroc(Y[idx, j], S[idx, j]) for j in range(Y.shape[1])])


def test_sets():
    """-> ptb-xl index, train / validation masks, {test set: (index, keep mask, dataset, bootstrap groups)}; exclusions as probe.main"""
    pt, ch = build_index("ptbxl"), build_index("chapman")
    kp, _ = _excl(pt)
    kc, _ = _excl(ch, ch.sha256.duplicated().values)
    tr, va = (pt.strat_fold <= 8).values & kp, (pt.strat_fold == 9).values & kp
    return pt, tr, va, {"ptbxl_fold10": (pt, (pt.strat_fold == 10).values & kp, "ptbxl", pt.patient_id.values),
                         "chapman_shaoxing": (ch, (ch.site == "shaoxing").values & kc, "chapman", None)}


def padded(name, df, d, ix):
    """-pad7 embeddings for rows ix of the full index (the padded file holds only test_rows)"""
    pos = {r: k for k, r in enumerate(np.flatnonzero(test_rows(df)))}
    return emb(name + "-pad7", d)[[pos[r] for r in ix]]


def part_a():
    pt, tr, va, sets = test_sets()
    Yp = pt[LABELS].values
    rows = []
    for model, taps in TAPS.items():
        for tap in taps:
            name = f"{model}-L{tap}"
            X = emb(name, "ptbxl")
            fits = [fit_probe(X, Yp[:, j], tr, va)[0] for j in range(len(LABELS))]
            for t, (df, keep, d, grp) in sets.items():
                ix = np.flatnonzero(keep)
                Y = df[LABELS].values[ix]
                Xo, Xp = emb(name, d)[ix], padded(name, df, d, ix)
                So, Sp = (np.column_stack([m.decision_function(x) for m in fits]) for x in (Xo, Xp))
                g = None if grp is None else grp[ix]
                B = np.array([[score(S, Y, i) for i in resamples(len(Y), g)] for S in (So, Sp)])  # (2, boot, L)
                full = np.array([score(S, Y, np.arange(len(Y))) for S in (So, Sp)])  # (2, L)
                groups = {**{l: [LABELS.index(l)] for l in LABELS}, "MACRO8": list(range(8)), "MACRO3": [LABELS.index(l) for l in M3]}
                for lab, j in groups.items():
                    o, p = full[0, j].mean(), full[1, j].mean()
                    dl = B[1][:, j].mean(1) - B[0][:, j].mean(1)
                    rows.append(dict(part="A", model=model, tap=tap, chosen=tap != 12, test_set=t, label=lab, n=len(ix), original=o, padded=p,
                                     delta=p - o, lo=np.percentile(dl, 2.5), hi=np.percentile(dl, 97.5), _boot=dl))
    df = pd.DataFrame(rows)
    out = []  # chosen-tap delta minus last-layer delta, paired (same resamples: fixed seed and rows)
    for (m, t, lab), g in df.groupby(["model", "test_set", "label"], sort=False):
        c, l = g[g.chosen].iloc[0], g[~g.chosen].iloc[0]
        dd = c._boot - l._boot
        out.append(dict(part="A-diff", model=m, tap=c.tap, chosen=True, test_set=t, label=lab, n=c.n, delta=c.delta - l.delta,
                        lo=np.percentile(dd, 2.5), hi=np.percentile(dd, 97.5)))
    return pd.concat([df.drop(columns="_boot"), pd.DataFrame(out)], ignore_index=True)


def part_b():
    rows = []
    for model, (last, ch) in TAPS.items():
        if model == "stmem": continue
        for tap in (last, ch):
            for sfx in ("", "-w5"):
                nm = model if tap == last and not sfx else f"{model}-L{tap}{sfx}"  # last-layer result with CODE-test is the unsuffixed one (L12 == it)
                d = pd.read_csv(os.path.join(RESULTS, f"{nm}_ptbxl_to_chapman.csv"))
                cells = [("MACRO:all4", "codetest", "MACRO3")] + [("MACRO:all", t, "MACRO8") for t in ("ptbxl_fold10", "chapman_shaoxing", "chapman_ningbo")]
                for key, t, lab in cells + [(l, "codetest", l) for l in M3]:  # macros, then code-test labels
                    r = d[(d.label == key) & (d.test_set == t)].iloc[0]
                    rows.append(dict(part="B", model=model, tap=tap, chosen=tap != last, variant="w5" if sfx else "10s", test_set=t,
                                     label=lab, n=r.n, auroc=r.auroc, lo=r.auroc_lo, hi=r.auroc_hi))
    return pd.DataFrame(rows)


def md_tables(a, b):
    f = lambda v, lo=None, hi=None: "n/a" if pd.isna(v) else f"{v:.3f}" if lo is None else f"{v:+.3f} [{lo:+.3f}, {hi:+.3f}]"
    L = ["## Padding after 7.336 seconds", "",
         "The probes trained on unmodified PTB-XL folds 1–9. Each cell gives AUROC before and after padding at sample 3668 (500 Hz), then the change with a paired 95% interval. The 1,000 bootstrap draws resample patients in PTB-XL and records in Shaoxing.", ""]
    A, D = a[a.part == "A"], a[a.part == "A-diff"]
    for t in A.test_set.unique():
        for labs, title in (("MACRO8 MACRO3 STach IAVB".split(), "macro and focus labels"), ("SB AF_AFL SR RBBB PVC PAC".split(), "other labels")):
            L += [f"{t}, {title}:", "", "| model | tap | " + " | ".join(labs) + " |", "|---|---|" + "---|" * len(labs)]
            for (m, tap), g in A[A.test_set == t].groupby(["model", "tap"], sort=False):
                g = g.set_index("label")
                L.append(f"| {m} | L{tap} | " + " | ".join(f"{g.original[l]:.3f} -> {g.padded[l]:.3f}; {f(g.delta[l], g.lo[l], g.hi[l])}" for l in labs) + " |")
            L.append("")
        L += [f"{t} change at the selected layer minus change at L12. Negative values mean the selected layer lost more.", "",
              "| model | MACRO8 | MACRO3 | STach | IAVB | SB | AF_AFL |", "|---|---|---|---|---|---|---|"]
        for m, g in D[D.test_set == t].groupby("model", sort=False):
            g = g.set_index("label")
            L.append(f"| {m} L{g.tap.iloc[0]} - L12 | " + " | ".join(f(g.delta[l], g.lo[l], g.hi[l]) for l in "MACRO8 MACRO3 STach IAVB SB AF_AFL".split()) + " |")
        L.append("")
    L += ["## First five seconds", "",
          "The 10s runs normalise the whole recording and average the two halves. The w5 runs normalise only the first half and refit the probes on folds 1–9. MACRO3 averages STach, IAVB and RBBB. MACRO8 covers the eight shared labels. Brackets give 95% intervals.", "",
          "| model | tap | variant | CODE-test MACRO3 | STach | IAVB | RBBB | PTB-XL f10 MACRO8 | Shaoxing MACRO8 | Ningbo MACRO8 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for (m, tap, v), g in b.groupby(["model", "tap", "variant"], sort=False):
        c = lambda t, l: (lambda r: f"{r.auroc:.3f} [{r.lo:.3f}, {r.hi:.3f}]")(g[(g.test_set == t) & (g.label == l)].iloc[0])
        L.append(f"| {m} | L{tap} | {v} | {c('codetest', 'MACRO3')} | " + " | ".join(c("codetest", l) for l in M3) + " | "
                 + " | ".join(c(t, "MACRO8") for t in ("ptbxl_fold10", "chapman_shaoxing", "chapman_ningbo")) + " |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    a = part_a()
    try: b = part_b()
    except FileNotFoundError as e: print("part B skipped:", e); b = pd.DataFrame(columns=["model", "tap", "variant", "test_set", "label", "auroc", "lo", "hi"])
    pd.concat([a, b], ignore_index=True).to_csv(os.path.join(RESULTS, "padding_check.csv"), index=False)
    path = os.path.join(RESULTS, "padding_check.md")
    verdict = "".join(open(path).read().partition("\n## Verdict")[1:]) if os.path.exists(path) else ""  # hand-written section, kept on rerun
    open(path, "w").write("# Padding check\n\n" + md_tables(a, b) + verdict)
