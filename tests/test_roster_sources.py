"""Every reading in the roster names its source and a source status."""
import collections
import csv
import pathlib
import re

import pytest

import bifonia.data

ROSTER = pathlib.Path(bifonia.data.__file__).parent / "data" / "heterophonic_homographs.csv"
PAPERS = pathlib.Path.home() / "Vault" / "TigreGotico" / "Papers"
STATUSES = {"sourced", "scraped", "rule", "unsourced"}
DATASET = "infopedia-pt-heterophones@b966ec32a565e35d5c4fc795b875630b7f159d00: https://www.infopedia.pt/"
PRIBERAM = "Languages/Portuguese/Orthography and Dictionaries/priberam_"
WIKTIONARY = "Wiktionary (en) "
LEXICON = "portuguese-unified-pronunciation-lexicon@23898e1437dc77e84681bb7ce5580a9b3e2d04ba: https://"
AULETE = "Aulete Digital "
ABL = "Pequeno Vocabulário Ortográfico 1943 p. "
DICTIONARIES = PAPERS / "Languages" / "Portuguese" / "Orthography and Dictionaries"
GRAMMAR = "Cunha & Cintra, Nova Gramática do Português Contemporâneo, p. "
NGPC = (PAPERS / "Languages" / "Portuguese" / "number-words"
        / "cunha_cintra_nova_gramatica_portugues_contemporaneo_djvu.txt")
RULING = "Miro (native speaker) ruling"
VARIABLE = "variable ó/ô"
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
            assert_sourced(src)
        elif status == "unsourced":
            assert src == "none", r


def assert_sourced(src):
    parts = src.split(SEP)
    for part in parts:
        if part.startswith(GRAMMAR):
            page, _, quote = part.removeprefix(GRAMMAR).partition("|")
            assert page.isdigit() and len(quote) > 1 and quote.endswith("|"), src
        if part.startswith(ABL):
            page, _, quote = part.removeprefix(ABL).partition("|")
            assert page.isdigit() and len(quote) > 1 and quote.endswith("|"), src
        if part.startswith(AULETE):
            _, _, quote = part.partition("|")
            assert len(quote) > 1 and quote.endswith("|"), src
    if VARIABLE in parts:
        assert any(p.startswith(PRIBERAM) for p in parts), src
    for part in parts:
        if part.startswith(PRIBERAM):
            path, _, quote = part.partition("|")
            assert path.endswith(".html") and len(quote) > 1 and quote.endswith("|"), src
        elif not part.startswith((GRAMMAR, ABL, AULETE)):
            assert part.startswith((DATASET, WIKTIONARY, LEXICON)) or part in (RULING, VARIABLE), src


def test_variable_alone_is_not_a_source():
    with pytest.raises(AssertionError):
        assert_sourced(VARIABLE)
    with pytest.raises(AssertionError):
        assert_sourced(VARIABLE + SEP + RULING)


def test_grammar_source_needs_a_page_and_a_quote():
    with pytest.raises(AssertionError):
        assert_sourced(GRAMMAR + "429: the verb is open")
    with pytest.raises(AssertionError):
        assert_sourced(GRAMMAR + "x|quote|")
    assert_sourced(GRAMMAR + "429|levo , levas|")


def test_status_counts(capsys):
    counts = collections.Counter(r["status"] for r in _rows())
    with capsys.disabled():
        print("\nroster status counts:", dict(sorted(counts.items())))
    assert counts == {"sourced": 363}
    assert counts["unsourced"] == 0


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
            elif part.startswith(GRAMMAR):
                quote = part.removeprefix(GRAMMAR).partition("|")[2].removesuffix("|")
                assert quote in " ".join(NGPC.read_text(encoding="utf-8").split()), r


@pytest.mark.skipif(not PAPERS.is_dir(), reason="the Papers library is local to the maintainers")
def test_aulete_and_abl_sources_are_in_the_saved_files():
    aulete = " ".join(re.sub(r"<[^>]+>", " ", (PAPERS / "Languages" / "Portuguese" / "Brazil" / "aulete_logo.html")
                             .read_text(encoding="utf-8", errors="replace")).split())
    seen = collections.Counter()
    for r in _rows():
        for part in r["source"].split(SEP):
            if part.startswith(AULETE):
                quote = part.partition("|")[2].removesuffix("|")
                assert quote in aulete, r
                seen["aulete"] += 1
            elif part.startswith(ABL):
                page = part.removeprefix(ABL).partition("|")[0]
                assert list(DICTIONARIES.glob(f"pvolp1943_p{page}_*.png")), r
                seen["abl"] += 1
    assert seen == {"aulete": 2, "abl": 3}


DATASET_URLS = pathlib.Path(__file__).parent / "fixtures" / "infopedia_pt_heterophones_urls.csv"


def test_bundled_infopedia_urls_equal_the_pinned_dataset():
    # Snapshot of word, ipa and url of infopedia-pt-heterophones at the pinned sha.
    with DATASET_URLS.open(encoding="utf-8") as fh:
        pinned = {(r["word"], r["ipa"]): r["url"] for r in csv.DictReader(fh)}
    bundled = ROSTER.parent / "infopedia_pt.csv"
    with bundled.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    key = lambda r: (r["word"], r["ipa"].replace("g", "ɡ"))
    matched = [r for r in rows if key(r) in pinned]
    assert len(matched) == 275
    assert [(r["word"], r["ipa"], r["url"]) for r in matched if r["url"] != pinned[key(r)]] == []
