"""Draw the benchmark plots in docs/img from benchmarks/results.json."""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).parent.parent
OUT = ROOT / "docs" / "img"
TABLES = json.loads((ROOT / "benchmarks" / "results.json").read_text(encoding="utf-8"))["tables"]
BLUE = "#2c6fbb"; GREY = "#b8c4d0"; GREEN = "#2e8b57"; ORANGE = "#e08a1e"


def colour(label):
    if "rules" in label and "ensemble" not in label:
        return BLUE
    if label.startswith("spaCy"):
        return ORANGE
    if "ensemble" in label:
        return GREEN
    return GREY


def bar_chart(rows, title, path):
    labels = [r["label"] for r in rows]
    vals = [r["scores"][0] for r in rows]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar(range(len(rows)), vals, color=[colour(l) for l in labels], edgecolor="white")
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.6, f"{v:.1f}", ha="center", fontsize=10, fontweight="bold")
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels([l.replace(" (", "\n(") for l in labels], fontsize=8)
    ax.set_ylim(0, 100); ax.set_ylabel("Accuracy (%)"); ax.set_title(title)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout(); plt.savefig(path, dpi=140); plt.close()


# 1) wild-set accuracy by approach (the table that scripts/benchmark_ood.py reproduces)
ood = TABLES["ood"]
bar_chart(ood["rows"], ood["columns"][1][0].upper() + ood["columns"][1][1:], OUT / "ood_accuracy.png")

# 2) spaCy, rules and the hybrid ensemble by subset of the older wild measurement
sub = TABLES["wild_subsets"]["rows"]
x = np.arange(len(sub)); w = 0.26
fig, ax = plt.subplots(figsize=(8, 4.5))
for off, col, name, c in [(-w, 1, "spaCy (POS→sense)", ORANGE), (0, 2, "rules", BLUE), (w, 3, "hybrid ensemble", GREEN)]:
    vals = [r["scores"][col] for r in sub]
    ax.bar(x + off, vals, w, label=name, color=c)
    for i, v in enumerate(vals):
        ax.text(i + off, v + 1, f"{v:.0f}", ha="center", fontsize=8)
ax.set_xticks(x); ax.set_xticklabels([f"{r['label']}\n(n={r['scores'][0]})" for r in sub])
ax.set_ylim(0, 105); ax.set_ylabel("Accuracy (%)")
n_all = next(r["scores"][0] for r in sub if r["label"] == "all")
ax.set_title(f"POS-separable vs same-POS readings (older wild set, {n_all:,} sentences)")
ax.legend(frameon=False, loc="lower left"); ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout(); plt.savefig(OUT / "ensemble_breakdown.png", dpi=140); plt.close()

# 3) balanced hard subset
bh = TABLES["balanced_hard"]
bar_chart(bh["rows"], "Balanced hard subset — " + bh["columns"][1].removeprefix("balanced hard subset ").strip("()"), OUT / "balanced_hard.png")
print("wrote ood_accuracy.png, ensemble_breakdown.png, balanced_hard.png")
