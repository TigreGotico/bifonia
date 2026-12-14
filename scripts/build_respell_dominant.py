"""Build bifonia/data/respell_dominant.csv, the dominant reading of each homograph
on real text.

The counts come from two Hugging Face datasets:

- TigreGotico/bifonia-pt-homographs-wild (``test.jsonl``, revision 3f1cdb6): real
  sentences, mostly encyclopedic, each with the sense of one homograph. The dominant
  sense of a word is its most frequent sense in that set; a tie goes to the sense that
  comes first in bifonia/data/heterophonic_homographs.csv.
- TigreGotico/bifonia-pt-homographs-gold (``gold.jsonl``, revision f1e90dc): sentences
  sampled per sense, so its counts are not frequencies. A gold row only shows that a
  sense occurs in non-encyclopedic text.

A word keeps its row only when its dominant reading is stable across both sets. A
"minority row" is a row whose sense has an IPA different from the dominant sense, so
the fixed reading is wrong for it. The word has no row when:

- minority rows are at least MAX_MINORITY (1/3) of its rows in the wild set or in the
  gold set. Below 1/3, the fixed reading is right at least twice as often as it is
  wrong. The gold set samples each sense on purpose, so a minority share of 1/3 there
  shows a minority sense that a curator found often enough to fill a sample.
- the dominant reading is not a verb, a verb reading has a different IPA, and that
  verb reading is at least MAX_VERB (1/5) of the rows in either set. The first person
  singular of the present ("eu gosto", "eu olho") is a frequent speech form that
  encyclopedic text almost never holds, so a noun reading must not be the default
  when the verb reading shows up in the samples at all often.

A word that the wild set does not hold has no row. bifonia.respell reads the file;
nothing reads the datasets at import time.

    python scripts/build_respell_dominant.py --wild test.jsonl --gold gold.jsonl
"""
import argparse
import collections
import csv
import json
import pathlib
from fractions import Fraction

from bifonia.data import HOMOGRAPHS

OUT = pathlib.Path(__file__).resolve().parent.parent / "bifonia" / "data" / "respell_dominant.csv"
MAX_MINORITY = Fraction(1, 3)
MAX_VERB = Fraction(1, 5)


def _counts(rows):
    counts = collections.defaultdict(collections.Counter)
    pos = {}
    for row in rows:
        counts[row["word"]][row["sense"]] += 1
        pos[row["word"], row["sense"]] = row["pos"]
    return counts, pos


def unstable_reason(word, sense, sets, pos):
    """Why the dominant ``sense`` of ``word`` is not a safe default, or None."""
    ipa = HOMOGRAPHS[word]
    for name, counts in sets.items():
        total = sum(counts[word].values())
        if not total:
            continue
        minority = {s: n for s, n in counts[word].items() if ipa[s] != ipa[sense]}
        if Fraction(sum(minority.values()), total) >= MAX_MINORITY:
            return f"{name} minority {sum(minority.values())}/{total}"
        verbs = sum(n for s, n in minority.items() if "VERB" in pos.get((word, s), ""))
        if "VERB" not in pos[word, sense] and Fraction(verbs, total) >= MAX_VERB:
            return f"{name} verb {verbs}/{total}"
    return None


def dominant(wild, gold):
    """Return ([(word, sense, sense_rows, word_rows)] sorted by word, {word: reason})."""
    wild_counts, wild_pos = _counts(wild)
    gold_counts, gold_pos = _counts(gold)
    pos = {**gold_pos, **wild_pos}
    sets = {"wild": wild_counts, "gold": gold_counts}
    table, removed = [], {}
    for word in sorted(wild_counts):
        counts = wild_counts[word]
        order = list(HOMOGRAPHS[word])
        sense = max(counts, key=lambda s: (counts[s], -order.index(s)))
        reason = unstable_reason(word, sense, sets, pos)
        if reason:
            removed[word] = reason
            continue
        table.append((word, sense, counts[sense], sum(counts.values())))
    return table, removed


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--wild", required=True, help="test.jsonl of bifonia-pt-homographs-wild")
    parser.add_argument("--gold", required=True, help="gold.jsonl of bifonia-pt-homographs-gold")
    args = parser.parse_args()
    sets = []
    for path in (args.wild, args.gold):
        with open(path, encoding="utf-8") as fh:
            sets.append([json.loads(line) for line in fh])
    table, removed = dominant(*sets)
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["word", "sense", "sense_rows", "word_rows"])
        writer.writerows(table)
    for word, reason in removed.items():
        print(f"removed {word}: {reason}")
    print(f"{len(sets[0])} wild + {len(sets[1])} gold rows in, "
          f"{len(table)} words out, {len(removed)} removed -> {OUT}")


if __name__ == "__main__":
    main()
