"""bifonia reads Portuguese tags only. Spellings of one tag reach the same lect
and the pt-pt locale; a tag of another language raises ValueError."""
import pytest

from bifonia import add_extra_diacritics, data
from bifonia.features import load_structural_vocs
from bifonia.vocab import portuguese_tag, voc


@pytest.mark.parametrize("tag, canonical", [
    ("pt", "pt-PT"),
    ("PT", "pt-PT"),
    ("pt-PT", "pt-PT"),
    ("pt_PT", "pt-PT"),
    ("pt-pt", "pt-PT"),
    (" pt_pt ", "pt-PT"),
    ("pt-Latn", "pt-PT"),
    ("pt-x-foo", "pt-PT-x-foo"),
    ("pt-PT-x-porto", "pt-PT-x-porto"),
    ("pt_br", "pt-BR"),
    ("PT-br", "pt-BR"),
    ("pt-Latn-BR", "pt-BR"),
    ("pt-BR-x-RJ", "pt-BR-x-rj"),
])
def test_a_portuguese_tag_takes_its_canonical_case(tag, canonical):
    assert portuguese_tag(tag) == canonical


@pytest.mark.parametrize("tag", ["en", "es-ES", "de_DE", "por", "br", "gl", "x-pt"])
def test_a_tag_of_another_language_raises(tag):
    with pytest.raises(ValueError, match="Portuguese only"):
        portuguese_tag(tag)
    with pytest.raises(ValueError):
        load_structural_vocs(tag)
    with pytest.raises(ValueError):
        add_extra_diacritics("o abono", tag)


@pytest.mark.parametrize("tag", ["pt-BR", "pt_br", "PT-br", "pt-Latn-BR"])
def test_brazilian_spellings_take_the_pt_br_rows(tag):
    assert data.lect_overrides(tag) == data.LECT_OVERRIDES["pt-BR"] != {}
    assert data.context_free_marks(tag) == data.CONTEXT_FREE_MARKS["pt-BR"] != {}


@pytest.mark.parametrize("tag", ["pt", "pt_PT", "pt-pt", "pt-x-foo", "pt-Latn"])
def test_tag_without_a_region_takes_the_pt_pt_rows(tag):
    assert data.context_free_marks(tag) == data.CONTEXT_FREE_MARKS["pt-PT"] != {}


def test_sentence_marks_follow_the_lect():
    # data/lect_overrides.csv: pt-BR «soma» is «sôma» in every sense.
    assert add_extra_diacritics("a soma", "pt_br") == "a sôma"


@pytest.mark.parametrize("tag", ["pt-PT", "pt_PT", "pt", "pt-BR", "pt-BR-x-sp"])
def test_every_portuguese_tag_reads_the_pt_pt_locale(tag):
    assert load_structural_vocs(tag) == load_structural_vocs("pt-pt") != {}
    assert voc("articles", tag) == voc("articles", "pt-pt")
    assert "o" in voc("articles", tag)
