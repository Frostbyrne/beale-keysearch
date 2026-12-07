"""Figures for the write-up (static PNG + the underlying numbers as tables in docs/index.md)."""
import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
BLUE, ORANGE, INK, INK2, SURF = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#fcfcfb"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": SURF, "axes.facecolor": SURF})
# Fig 1: run-length survival under wrong keys vs observed B1 run
ext = json.load(open(ROOT / "results" / "doi_coupling_b1_extended.json"))
sv = {int(k): v for k, v in ext["run_tail"]["survival"].items() if v > 0}
fig, ax = plt.subplots(figsize=(7, 4))
ks = sorted(sv)
ax.semilogy(ks, [sv[k] for k in ks], color=BLUE, lw=2, marker="o", ms=8, label="B1 numbers, 1.46M wrong keys")
import numpy as np
b = ext["run_tail"]["loglinear_slope"]; k0 = ks[0]; a = np.log(sv[k0]) - b * k0
xx = np.arange(k0, 18); ax.semilogy(xx, np.exp(a + b * xx), color=BLUE, lw=1.5, ls="--", label="log-linear tail fit")
ax.axvline(17, color=ORANGE, lw=2); ax.text(16.8, 1e-3, "B1 decoded with the\npamphlet's Declaration:\nrun of 17", ha="right", color=INK, fontsize=10)
ax.set_xlabel("longest Gillogly-type run (letters)"); ax.set_ylabel("P(longest run ≥ k)")
ax.grid(axis="y", color="#e6e5e0", lw=0.8); ax.legend(frameon=False, loc="lower left")
ax.set_title("B1's alphabetic run is impossible for an independent key (fit: P ≈ 1.4×10⁻¹⁰)", fontsize=11, color=INK, loc="left")
fig.tight_layout(); fig.savefig(ROOT / "docs" / "fig" / "b1_run_tail.png", dpi=150)
# Fig 2: power by encoder miscount steps
s = json.load(open(ROOT / "results" / "summary_all.json")) if (ROOT / "results" / "summary_all.json").exists() \
    else json.load(open(ROOT / "results" / "summary_gutenberg.json"))
fig, ax = plt.subplots(figsize=(7, 4))
for kind, col, lab in (("B1like", BLUE, "B1-like (prose, 520 numbers ≤2906)"), ("B3like", ORANGE, "B3-like (names list, 618 numbers ≤975)")):
    d = s["power"][kind]["by_miscount_steps"]; xs = sorted(d, key=int)
    ax.plot([int(x) for x in xs], [100 * d[x][1] for x in xs], color=col, lw=2, marker="o", ms=8, label=lab)
ax.set_ylim(0, 105); ax.set_xlabel("cumulative miscounts made by the simulated encoder (5 = 5+)")
ax.set_ylabel("planted keys recovered (%)"); ax.grid(axis="y", color="#e6e5e0", lw=0.8); ax.legend(frameon=False, loc="lower left")
ax.set_title("Power: planted keys recovered under the pre-registered rule", fontsize=11, color=INK, loc="left")
fig.tight_layout(); fig.savefig(ROOT / "docs" / "fig" / "power.png", dpi=150)
print("ok")
