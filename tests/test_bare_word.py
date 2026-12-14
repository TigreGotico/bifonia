import pytest

from bifonia import add_extra_diacritics


@pytest.mark.parametrize("word, lang, expected", [
    ("sopro", "pt-PT", "sôpro"),
    ("despojo", "pt-PT", "despôjo"),
    ("golfo", "pt-BR", "gôlfo"),
    ("encosto", "pt-BR", "encôsto"),
    ("colher", "pt-PT", "colhér"),
])
def test_a_word_alone_takes_the_noun_reading(word, lang, expected):
    assert add_extra_diacritics(word, lang=lang) == expected


def test_a_sentence_initial_first_person_verb_stays_a_verb():
    assert add_extra_diacritics("Sopro as velas.", lang="pt-PT") == "Sópro as velas."
