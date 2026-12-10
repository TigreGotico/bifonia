"""Draw docs/img/tagger_models.png from benchmarks/tagger_models.json."""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
results = json.loads((ROOT / "benchmarks" / "tagger_models.json").read_text(encoding="utf-8"))


def acc(system, name):
    s = results[system]["sets"][name]
    return s.get("sense_acc_filtered", s["sense_acc"])


systems = sorted(results, key=lambda k: acc(k, "wild"))
height = 0.4
fig, ax = plt.subplots(figsize=(9, 0.5 * len(systems) + 1.5), facecolor="white")
for i, system in enumerate(systems):
    ax.barh(i + height / 2, acc(system, "wild"), height, color="#2c6fbb", label="wild set" if i == 0 else None)
    ax.barh(i - height / 2, acc(system, "positivo"), height, color="#e08a1e", label="Positivo set" if i == 0 else None)
ax.set_yticks(range(len(systems)), systems, fontsize=8)
ax.set_xlim(min(acc(s, n) for s in systems for n in ("wild", "positivo")) - 3, 100)
ax.set_xlabel("sense accuracy (%) with the tag hint of add_extra_diacritics")
ax.legend(loc="lower left")
ax.grid(axis="x", alpha=0.3)
fig.tight_layout()
fig.savefig(ROOT / "docs" / "img" / "tagger_models.png", dpi=150, facecolor="white")
