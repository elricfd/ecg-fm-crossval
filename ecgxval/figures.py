"""figures from the committed result csvs (no data or weights needed) -> figures/*.png
run: .venv/bin/python -m ecgxval.figures"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from .probe import RESULTS, chosen, taps

OUT = os.path.normpath(os.path.join(RESULTS, "..", "figures"))
MODELS = {"ecgfm": "ECG-FM", "hubert": "HuBERT-ECG", "stmem": "ST-MEM"}
SETS = {"ptbxl_fold10": "PTB-XL fold 10", "chapman_shaoxing": "Shaoxing", "chapman_ningbo": "Ningbo", "codetest": "CODE-test"}
BG, INK, DIM, GRID = "#000000", "#ffffff", "#9a9a9a", "#2a2a2a"
plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG, "savefig.dpi": 200, "savefig.bbox": "tight",
                     "font.size": 9, "text.color": INK, "axes.labelcolor": DIM, "axes.titlesize": 9, "axes.titlelocation": "left",
                     "xtick.color": DIM, "ytick.color": DIM, "axes.edgecolor": GRID, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})
layer = lambda tap: int(tap.split("-L")[1])
key = lambda mfc, text: Line2D([], [], ls="", marker="o", ms=7, mfc=mfc, mec=INK, mew=1.5, label=text)


def macro(name, k="MACRO:all"):
    """macro rows of one probe run, indexed by test set"""
    d = pd.read_csv(os.path.join(RESULTS, f"{name}_ptbxl_to_chapman.csv"))
    return d[d.label == k].set_index("test_set")[["auroc", "auroc_lo", "auroc_hi"]]


def layer_sweep():
    """8-label macro auroc per transformer layer; band = 95% ci. cnn / patch tap left out (far lower for all three)"""
    style = {"ptbxl_fold10": dict(color=DIM, mfc=DIM, mec=BG), "chapman_shaoxing": dict(color=INK, mfc=INK, mec=BG),
             "chapman_ningbo": dict(color=INK, mfc=BG, mec=INK)}
    fig, axes = plt.subplots(1, 3, figsize=(9, 3), sharey=True)
    for ax, (m, title) in zip(axes, MODELS.items()):
        ts = taps(m)[1:]
        M, x = pd.concat({t: macro(t) for t in ts}), [layer(t) for t in ts]
        for s, st in style.items():
            d = M.xs(s, level=1)
            ax.fill_between(x, d.auroc_lo, d.auroc_hi, color=st["color"], alpha=0.15, lw=0)
            ax.plot(x, d.auroc, lw=2, marker="o", ms=6.5, mew=1.5, label=SETS[s], **st)
        best = layer(chosen(m)[0])
        ax.axvline(best, color=DIM, lw=1.5, ls=(0, (6, 4)), zorder=0)
        side = -1 if best > 6 else 1  # label on the side with room
        ax.text(best + 0.25 * side, 0.853, f"chosen on\nvalidation: L{best}", color=DIM, va="bottom", ha="left" if side > 0 else "right")
        ax.set(title=title, xticks=x, xlabel="transformer layer", ylim=(0.85, 0.985))
        ax.grid(axis="y")
    axes[0].set_ylabel("macro AUROC, 8 labels")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.08))
    fig.savefig(os.path.join(OUT, "layer_sweep.png"))


def paired_dots(ax, rows, title):
    """rows [(label, a, b)], a and b = (auroc, lo, hi): a hollow above, b filled below, whisker = 95% ci"""
    for y, (_, a, b) in enumerate(rows):
        for (v, lo, hi), mfc, dy in ((a, BG, -0.16), (b, INK, 0.16)):
            ax.plot([lo, hi], [y + dy] * 2, color=DIM, lw=1.2, solid_capstyle="butt")
            ax.plot(v, y + dy, "o", ms=7, mfc=mfc, mec=INK, mew=1.5)
    ax.set(title=title, yticks=range(len(rows)), yticklabels=[r[0] for r in rows], ylim=(len(rows) - 0.5, -0.5))
    ax.tick_params(axis="y", length=0, labelcolor=INK)
    ax.grid(axis="x")


def last_vs_chosen():
    """macro auroc at the last layer and at the validation-chosen layer, per test set (code-test: the 3 labels it can score)"""
    best = {m: chosen(m)[0] for m in MODELS}
    fig, axes = plt.subplots(1, 4, figsize=(9, 2.3), sharex=True, sharey=True)
    for ax, (s, title) in zip(axes, SETS.items()):
        k = "MACRO:all4" if s == "codetest" else "MACRO:all"
        rows = [(f"{MODELS[m]} (L{layer(best[m])})", macro(m, k).loc[s], macro(best[m], k).loc[s]) for m in MODELS]
        paired_dots(ax, rows, title + (", 3 labels" if s == "codetest" else ", 8 labels"))
        ax.set(xlim=(0.84, 1.0), xticks=[0.85, 0.9, 0.95, 1.0], xlabel="macro AUROC")
    fig.legend(handles=[key(BG, "last layer (L12)"), key(INK, "validation-chosen layer (in brackets)")], loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.12))
    fig.savefig(os.path.join(OUT, "last_vs_chosen.png"))


def codetest_padding():
    """code-test 3-label macro: whole 10 s record (zero-padded when short) against the first 5 s window, from padding_check.csv part B"""
    d = pd.read_csv(os.path.join(RESULTS, "padding_check.csv"))
    d = d[(d.part == "B") & (d.test_set == "codetest") & (d.label == "MACRO3")].set_index(["model", "tap", "variant"])[["auroc", "lo", "hi"]]
    rows = [(f"{MODELS[m]} L{t}", d.loc[m, t, "10s"], d.loc[m, t, "w5"]) for m, t in dict.fromkeys(i[:2] for i in d.index)]
    fig, ax = plt.subplots(figsize=(6, 2.4))
    paired_dots(ax, rows, "CODE-test, 3 labels")
    ax.set(xlim=(0.86, 1.0), xlabel="macro AUROC")
    fig.legend(handles=[key(BG, "10 s record, zero-padded when short"), key(INK, "first 5 s only, no padding")], loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.1))
    fig.savefig(os.path.join(OUT, "codetest_padding.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    layer_sweep(); last_vs_chosen(); codetest_padding()
    print("wrote", sorted(os.listdir(OUT)))
