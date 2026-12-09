"""Regression set: every row of the two Positivo sets (176 and 205 sentences, pt-BR).

Each row names a target word, its occurrence and the gold vowel of a dictionary (the
`source` column). An open gold vowel (ɛ, ɔ) needs the acute mark on the target word;
a closed one (e, o) needs no acute mark.
"""
import csv
import re
from pathlib import Path

import pytest

from bifonia import add_extra_diacritics

DATA = Path(__file__).parent / "data"
WORD = re.compile(r"\w+")


# Rows that need a verb cue that cannot tell a noun from a verb; the word stays bare.
MISSING_CUE = {
    "b-r015-molho": "strong adverb with a bare noun after the word (only 'não' takes one)",
    "b-r025-seco": "clause-opening time phrase 'depois do banho'",
    "b-r061-conserto": "weak adverb 'também' with a bare plural after the word",
    "b-r091-força": "3sg verb after a subject phrase",
    "b-r099-sopro": "clause-opening time phrase 'antes de dormir'",
    "b-r115-relevo": "strong adverb with a bare plural after the word",
    "b-r119-logro": "strong adverb with an adjective after the word",
    "b-r145-modelo": "strong adverb with a bare plural after the word",
    "b-r161-esposo": "strong adverb with a bare plural after the word",
    "b-r181-interesse": "subjunctive after an article subject ('que o assunto interesse')",
}


def _rows():
    rows = []
    for name in ("positivo_set_a.tsv", "positivo_set_b.tsv"):
        with (DATA / name).open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                rid = f"{name[13]}-{row['id']}-{row['target_word']}"
                marks = [pytest.mark.xfail(strict=True, reason=MISSING_CUE[rid])] if rid in MISSING_CUE else []
                rows.append(pytest.param(row, id=rid, marks=marks))
    return rows


@pytest.mark.parametrize("row", _rows())
def test_target_word_mark(row):
    out = add_extra_diacritics(row["sentence"], "pt-BR")
    marked = [m.group(0) for m in WORD.finditer(out)]
    plain = [m.group(0) for m in WORD.finditer(row["sentence"])]
    assert len(marked) == len(plain)
    index = [i for i, w in enumerate(plain) if w.lower() == row["target_word"].lower()][int(row["occurrence"]) - 1]
    opened = any(a != b and a in "éóÉÓ" for a, b in zip(marked[index], plain[index]))
    assert opened == (row["gold_vowel"] in "ɛɔ"), (row["sentence"], out, row["source"])
