"""A word followed by "de" and a bare noun takes the noun reading (#119).

Expected IPA: bifonia/data/infopedia_pt.csv (espeto NOUN ɨʃˈpetu, sopro NOUN ˈsopɾu,
conserto NOUN [e]).
"""
import pytest

from bifonia import add_extra_diacritics


@pytest.mark.parametrize("sentence, lang, expected", [
    ("em casa de ferreiro, espeto de pau", "pt-BR", "em casa de ferreiro, espêto de pau"),
    ("em casa de ferreiro, espeto de pau", "pt-PT", "em casa de ferreiro, espêto de pau"),
    ("espeto de pau", "pt-BR", "espêto de pau"),
    ("sopro de vento", "pt-PT", "sôpro de vento"),
])
def test_noun_before_de_noun(sentence, lang, expected):
    assert add_extra_diacritics(sentence, lang=lang) == expected


@pytest.mark.parametrize("sentence, expected", [
    ("Gosto de café.", "Gósto de café."),
    ("Choro de alegria quando te vejo.", "Chóro de alegria quando te vejo."),
    ("Troco de casaco antes de sair.", "Tróco de casaco antes de sair."),
])
def test_verb_before_de_stays_a_verb(sentence, expected):
    assert add_extra_diacritics(sentence, lang="pt-PT") == expected
