"""The dominant reading of each homograph as an orthography2ipa respell fragment.

The fragment follows section 3.2.1 of the o2i IR v1 (``docs/ir/o2i-ir-v1.md`` in
orthography2ipa): ``words`` is an exact lookup on the casefolded word, and a hit skips
the ``rewrite`` rows. The fragment has no rewrite rows.

It is a fallback for a run without bifonia. Each word gets one fixed reading, the
dominant sense of ``data/respell_dominant.csv`` (``scripts/build_respell_dominant.py``),
and its value is the form that :func:`bifonia.add_extra_diacritics` writes for that
sense (sede -> séde). The context rules of bifonia choose the reading per sentence and
are more accurate; the fragment lists them in ``unsupported``.
Run ``python -m bifonia.respell`` to print the fragment.
"""
from __future__ import annotations

import csv
import json
import pathlib
import re
import sys
import unicodedata
from typing import Dict, List, Mapping, Tuple

from bifonia import _DIACRITIZED
from bifonia.data import HOMOGRAPHS

_CSV = pathlib.Path(__file__).parent / "data" / "respell_dominant.csv"

UNSUPPORTED: Dict[str, str] = {
    "context-rules": "bifonia chooses the reading of a homograph from its sentence "
                     "(add_extra_diacritics); the fragment gives one fixed reading per word",
    "no-stable-count": "a homograph that bifonia-pt-homographs-wild does not hold, or whose "
                       "dominant reading is not stable across the wild and gold sets, has no "
                       "dominant reading, so o2i reads the bare word",
    "unmarked-reading": "the dominant reading takes no mark (para as a preposition), "
                        "so o2i reads the bare word",
}


def dominant() -> Dict[str, str]:
    """Return {word: dominant sense} from ``data/respell_dominant.csv``."""
    with _CSV.open(encoding="utf-8") as fh:
        return {row["word"]: row["sense"] for row in csv.DictReader(fh)}


def apply(fragment: Mapping, word: str) -> str:
    """The respell step of section 3.2.1 on ``word``, with Python ``re`` as section 5.2 says."""
    part = fragment["respell"]
    key = unicodedata.normalize("NFC", word.casefold())
    if key in part["words"]:
        return part["words"][key]
    spelled = key
    for row in part["rewrite"]:
        spelled = re.sub(row["pattern"], row["template"], spelled)
    return word if spelled == key else spelled


def build() -> Tuple[dict, Dict[str, List[str]]]:
    """The pt-PT fragment, and the homographs it leaves out, by step of :data:`UNSUPPORTED`."""
    senses = dominant()
    words: Dict[str, str] = {}
    left_out: Dict[str, List[str]] = {name: [] for name in UNSUPPORTED}
    for word in sorted(HOMOGRAPHS):
        left_out["context-rules"].append(word)
        if word not in senses:
            left_out["no-stable-count"].append(word)
            continue
        form = _DIACRITIZED.get((word, senses[word]))
        if form is None:
            left_out["unmarked-reading"].append(word)
            continue
        words[unicodedata.normalize("NFC", word.casefold())] = unicodedata.normalize("NFC", form.casefold())
    fragment = {
        "ir_version": 1,
        "langs": ["pt-PT"],
        "respell": {"words": words, "rewrite": []},
        "unsupported": sorted(f"{name}: {reason} ({len(left_out[name])} words)"
                              for name, reason in UNSUPPORTED.items()),
    }
    return fragment, left_out


if __name__ == "__main__":
    json.dump(build()[0], sys.stdout, ensure_ascii=False, indent=1, sort_keys=True)
    sys.stdout.write("\n")
