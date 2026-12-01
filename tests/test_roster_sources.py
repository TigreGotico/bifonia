"""Every reading in the roster names its source and a source status."""
import collections
import csv
import pathlib

import pytest

import bifonia.data

ROSTER = pathlib.Path(bifonia.data.__file__).parent / "data" / "heterophonic_homographs.csv"
PAPERS = pathlib.Path.home() / "Vault" / "TigreGotico" / "Papers"
STATUSES = {"sourced", "scraped", "rule", "unsourced"}
DATASET = "infopedia-pt-heterophones@b966ec32a565e35d5c4fc795b875630b7f159d00: https://www.infopedia.pt/"
PRIBERAM = "Languages/Portuguese/Orthography and Dictionaries/priberam_"
RULING = "Miro (native speaker) ruling"
SEP = " ; "


def _rows():
    with ROSTER.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_header_keeps_the_column_order():
    with ROSTER.open(encoding="utf-8") as fh:
        assert next(csv.reader(fh)) == ["word", "sense", "pos", "ipa", "source", "status"]


def test_every_row_has_a_source_and_a_known_status():
    bad = [(r["word"], r["sense"]) for r in _rows()
           if not r["source"] or r["status"] not in STATUSES]
    assert bad == []


def test_status_matches_the_source_kind():
    for r in _rows():
        src, status = r["source"], r["status"]
        if status == "scraped":
            assert src.startswith("https://www.infopedia.pt/"), r
        elif status == "sourced":
            for part in src.split(SEP):
                if part.startswith(PRIBERAM):
                    path, _, quote = part.partition("|")
                    assert path.endswith(".html") and len(quote) > 1 and quote.endswith("|"), r
                else:
                    assert part.startswith(DATASET) or part == RULING, r
        elif status == "unsourced":
            assert src == "none", r


def test_status_counts(capsys):
    counts = collections.Counter(r["status"] for r in _rows())
    with capsys.disabled():
        print("\nroster status counts:", dict(sorted(counts.items())))
    assert counts == {"sourced": 285, "scraped": 9, "unsourced": 5}


@pytest.mark.skipif(not PAPERS.is_dir(), reason="the Papers library is local to the maintainers")
def test_sourced_quote_is_in_the_saved_file():
    for r in _rows():
        if r["status"] != "sourced":
            continue
        for part in r["source"].split(SEP):
            if part.startswith(PRIBERAM):
                path, _, quote = part.partition("|")
                text = (PAPERS / path).read_text(encoding="utf-8")
                assert "|" + quote in text, r
