"""Build bifonia/data/respell_dominant.csv, the dominant reading of each homograph
on real text.

The counts come from the Hugging Face dataset
TigreGotico/bifonia-pt-homographs-wild (``test.jsonl``, revision 80d3c6b): real
sentences, each with the sense of one homograph. The dominant sense of a word is
its most frequent sense in that set; a tie goes to the sense that comes first in
bifonia/data/heterophonic_homographs.csv. A word that the set does not hold has
no row. bifonia.respell reads the file; nothing reads the dataset at import time.

    python scripts/build_respell_dominant.py --wild test.jsonl
"""
import argparse
import collections
import csv
import json
import pathlib

from bifonia.data import HOMOGRAPHS

OUT = pathlib.Path(__file__).resolve().parent.parent / "bifonia" / "data" / "respell_dominant.csv"


def dominant(rows):
    """Return [(word, sense, sense_rows, word_rows)] sorted by word."""
    counts = collections.defaultdict(collections.Counter)
    for row in rows:
        counts[row["word"]][row["sense"]] += 1
    out = []
    for word in sorted(counts):
        order = list(HOMOGRAPHS[word])
        sense = max(counts[word], key=lambda s: (counts[word][s], -order.index(s)))
        out.append((word, sense, counts[word][sense], sum(counts[word].values())))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--wild", required=True, help="test.jsonl of bifonia-pt-homographs-wild")
    args = parser.parse_args()
    with open(args.wild, encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh]
    table = dominant(rows)
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["word", "sense", "sense_rows", "word_rows"])
        writer.writerows(table)
    print(f"{len(rows)} rows in, {len(table)} words out -> {OUT}")


if __name__ == "__main__":
    main()
