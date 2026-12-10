"""Write the tables of docs/tagger_models.md from benchmarks/tagger_models.json.

Each table sits between ``<!-- tagger:NAME -->`` and ``<!-- /tagger:NAME -->``.
Run ``python scripts/tagger_models_table.py`` after a change to the JSON file.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "benchmarks" / "tagger_models.json"
PAGE = ROOT / "docs" / "tagger_models.md"
BLOCK = re.compile(r"(<!-- tagger:(\w+) -->\n).*?(<!-- /tagger:\2 -->)", re.S)
SETS = ("test", "sentences", "wild", "positivo")


def _num(value, fmt="{:.2f}"):
    return "-" if value is None else fmt.format(value)


def _sense(system, name, key):
    s = system["sets"][name]
    mark = "\\*" if name == "test" and "sample_seed0" in s else ""
    return _num(s.get(key)) + mark


def _order(results):
    return sorted(results.values(), key=lambda v: -(v["sets"]["wild"]["sense_acc_filtered" if "sense_acc_filtered" in v["sets"]["wild"] else "sense_acc"]))


def table(results, name):
    if name == "tagger":
        head = ["System", "Size (MB)", "Sentences/s", "Tag acc. test", "Tag acc. wild", "Tag-only acc. test", "Tag-only acc. wild"]
        rows = [[v["system"], _num(v["size_mb"], "{:.0f}"), _num(v.get("sent_per_s"), "{:.1f}"),
                 _num(v["sets"]["test"].get("tag_acc")), _num(v["sets"]["wild"].get("tag_acc")),
                 _num(v["sets"]["test"].get("tag_only_acc")), _num(v["sets"]["wild"].get("tag_only_acc"))]
                for v in _order(results)]
    else:
        key = "sense_acc" if name == "raw" else "sense_acc_filtered"
        head = ["System", "test", "sentences", "wild", "Positivo"]
        rows = []
        for v in _order(results):
            use = key if key in v["sets"]["wild"] else "sense_acc"
            rows.append([v["system"]] + [_sense(v, s, use) for s in SETS])
    out = "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n"
    return out + "".join("| " + " | ".join(r) + " |\n" for r in rows)


def build_page(text, results):
    return BLOCK.sub(lambda m: m.group(1) + table(results, m.group(2)) + m.group(3), text)


if __name__ == "__main__":
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    PAGE.write_text(build_page(PAGE.read_text(encoding="utf-8"), results), encoding="utf-8")
