"""Write ``bifonia/data/plural_forms.csv``: the plural of each noun or adjective pair.

A roster word that ends in -a or -e and has a NOUN or ADJ sense gets the regular
plural (the word and "s") when that plural is not a roster word. The plural takes
each NOUN or ADJ sense of the singular. Its IPA is the singular IPA and ʃ, the rule
of the roster rows of pesas, olhas and soltas. Run ``python scripts/gen_plural_forms.py``
to rewrite the table, or ``--check`` to fail when the committed table differs.
See ``docs/plural_forms.md``.
"""
import argparse
import csv
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "bifonia" / "data"
ROSTER = DATA / "heterophonic_homographs.csv"
TABLE = DATA / "plural_forms.csv"
COLUMNS = ["word", "sense", "pos", "ipa", "source", "status"]
ENDINGS = ("a", "e")
KEPT_POS = ("NOUN", "ADJ")
# A singular whose plural is another frequent word, so the singular senses do not carry over.
EXCLUDED = {"este": "estes is the demonstrative, closed e"}


def read_roster():
    with ROSTER.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def generate(roster):
    """Return the table rows of the plurals, sorted by word and kept in roster order by sense."""
    heads = {row["word"] for row in roster}
    rows = []
    for row in roster:
        word = row["word"]
        pos = [p for p in row["pos"].split("|") if p in KEPT_POS]
        if not pos or not word.endswith(ENDINGS) or word in EXCLUDED or word + "s" in heads:
            continue
        rows.append({"word": word + "s", "sense": row["sense"], "pos": "|".join(pos),
                     "ipa": row["ipa"] + "ʃ",
                     "source": f"generated from {word}: its IPA and the plural ending ʃ",
                     "status": "generated"})
    return sorted(rows, key=lambda r: r["word"])


def render(rows):
    out = []
    writer = csv.DictWriter(_Lines(out), COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return "".join(out)


class _Lines:
    def __init__(self, out):
        self.out = out

    def write(self, text):
        self.out.append(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 when the table differs")
    args = ap.parse_args()
    rows = generate(read_roster())
    text = render(rows)
    words = len({r["word"] for r in rows})
    if args.check:
        if TABLE.read_text(encoding="utf-8") != text:
            print(f"{TABLE.name} differs from the generated table", file=sys.stderr)
            return 1
        print(f"{TABLE.name}: {len(rows)} rows, {words} plural forms, equal to the script output")
        return 0
    TABLE.write_text(text, encoding="utf-8")
    print(f"{TABLE.name}: {len(rows)} rows, {words} plural forms")
    return 0


if __name__ == "__main__":
    sys.exit(main())
