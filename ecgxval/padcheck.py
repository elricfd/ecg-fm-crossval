"""padding check. A: probes trained on the standard training embeddings score original vs zero-padded (after 7.336 s) test embeddings
of ptb-xl fold 10 and chapman shaoxing (made with embed --pad-after 7.336 --subset). B: summary of the first-5-s-window runs (embed
--first-window-only, then probe on the -w5 model names). writes results/padding_check.csv and the tables of padding_check.md.
run: .venv/bin/python -m ecgxval.padcheck"""
import os
import numpy as np, pandas as pd
from .data import ROOT, build_index
from .embed import test_rows
from .labels import NAMES
from .probe import RESULTS, _excl, auroc, fit_probe, resamples
from .probe import N_BOOT

TAPS = {"ecgfm": (12, 6), "hubert": (12, 4), "stmem": (12, 8)}  # last layer, validation-chosen
LABELS = ["AF_AFL", "SR", "SB", "STach", "IAVB", "RBBB", "PVC", "PAC"]  # the 8 shared labels
M3 = ["STach", "IAVB", "RBBB"]
emb = lambda n, d: np.load(os.path.join(ROOT, "emb", f"{n}_{d}.npy")).astype(np.float64)


def score(S, Y, idx):
    return np.array([auroc(Y[idx, j], S[idx, j]) for j in range(Y.shape[1])])


def part_a():
    pt, ch = build_index("ptbxl"), build_index("chapman")
    kp, _ = _excl(pt)
    kc, _ = _excl(ch, ch.sha256.duplicated().values)
    tr, va = (pt.strat_fold <= 8).values & kp, (pt.strat_fold == 9).values & kp
    sets = {"ptbxl_fold10": (pt, (pt.strat_fold == 10).values & kp, "ptbxl", pt.patient_id.values),
            "chapman_shaoxing": (ch, (ch.site == "shaoxing").values & kc, "chapman", None)}
    Yp = pt[LABELS].values
    rows = []
    for model, taps in TAPS.items():
        for tap in taps:
            name = f"{model}-L{tap}"
            X = emb(name, "ptbxl")
            fits = [fit_probe(X, Yp[:, j], tr, va)[0] for j in range(len(LABELS))]
            for t, (df, keep, d, grp) in sets.items():
                sub = np.flatnonzero(test_rows(df))  # padded file holds these rows
                pos = {r: k for k, r in enumerate(sub)}
                ix = np.flatnonzero(keep)
                Y = df[LABELS].values[ix]
                Xo, Xp = emb(name, d)[ix], emb(name + "-pad7", d)[[pos[r] for r in ix]]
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
                f = os.path.join(RESULTS, f"{nm}_ptbxl_to_chapman.csv")
                d = pd.read_csv(f)
                for key, ts in (("MACRO:all4", ["codetest"]), ("MACRO:all", ["ptbxl_fold10", "chapman_shaoxing", "chapman_ningbo"])):
                    for t in ts:
                        r = d[(d.label == key) & (d.test_set == t)].iloc[0]
                        rows.append(dict(part="B", model=model, tap=tap, chosen=tap != last, variant="w5" if sfx else "10s", test_set=t,
                                         label="MACRO3" if key == "MACRO:all4" else "MACRO8", n=r.n, auroc=r.auroc, lo=r.auroc_lo, hi=r.auroc_hi))
                if True:  # per label on code-test
                    for l in M3:
                        r = d[(d.label == l) & (d.test_set == "codetest")].iloc[0]
                        rows.append(dict(part="B", model=model, tap=tap, chosen=tap != last, variant="w5" if sfx else "10s", test_set="codetest",
                                         label=l, n=r.n, auroc=r.auroc, lo=r.auroc_lo, hi=r.auroc_hi))
    return pd.DataFrame(rows)


def md_tables(a, b):
    f = lambda v, lo=None, hi=None: "n/a" if pd.isna(v) else f"{v:.3f}" if lo is None else f"{v:+.3f} [{lo:+.3f}, {hi:+.3f}]"
    L = ["## A. Original vs zero-padded after 7.336 s (3668 samples at 500 Hz), probes trained on unmodified PTB-XL folds 1-9", "",
         "Cells: original -> padded, then delta (padded minus original) with 95% paired bootstrap CI (1000 resamples, patients for PTB-XL, records for Shaoxing).", ""]
    A, D = a[a.part == "A"], a[a.part == "A-diff"]
    for t in A.test_set.unique():
        for labs, title in (("MACRO8 MACRO3 STach IAVB".split(), "macro and focus labels"), ("SB AF_AFL SR RBBB PVC PAC".split(), "other labels")):
            L += [f"{t}, {title}:", "", "| model | tap | " + " | ".join(labs) + " |", "|---|---|" + "---|" * len(labs)]
            for (m, tap), g in A[A.test_set == t].groupby(["model", "tap"], sort=False):
                g = g.set_index("label")
                L.append(f"| {m} | L{tap} | " + " | ".join(f"{g.original[l]:.3f} -> {g.padded[l]:.3f}; {f(g.delta[l], g.lo[l], g.hi[l])}" for l in labs) + " |")
            L.append("")
        L += [f"{t}, delta of chosen tap minus delta of last layer (negative = chosen tap loses more):", "",
              "| model | MACRO8 | MACRO3 | STach | IAVB | SB | AF_AFL |", "|---|---|---|---|---|---|---|"]
        for m, g in D[D.test_set == t].groupby("model", sort=False):
            g = g.set_index("label")
            L.append(f"| {m} L{g.tap.iloc[0]} - L12 | " + " | ".join(f(g.delta[l], g.lo[l], g.hi[l]) for l in "MACRO8 MACRO3 STach IAVB SB AF_AFL".split()) + " |")
        L.append("")
    L += ["## B. First 5 s window only (no averaging over halves), normalised over those 5 s; probes retrained on PTB-XL folds 1-9", "",
          "AUROC with 95% CI. 10s = existing pipeline (two halves, whole 10 s record normalised). MACRO3 = STach, IAVB, RBBB on CODE-test; MACRO8 = 8-label macro.", "",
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
    open(os.path.join(RESULTS, "padding_check.md"), "w").write("# Padding check\n\n" + md_tables(a, b))
