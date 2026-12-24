"""A word followed by "de" and a bare noun takes the noun reading (#119).

Expected IPA: bifonia/data/heterophonic_homographs.csv (espeto NOUN ɨʃˈpetu, sopro NOUN ˈsopɾu,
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
    ("Choro de emoção.", "Chóro de emoção."),
    ("Choro de felicidade.", "Chóro de felicidade."),
    ("Choro de raiva.", "Chóro de raiva."),
    ("Toco de ouvido.", "Tóco de ouvido."),
    ("Almoço de pé.", "Almóço de pé."),
])
def test_verb_before_de_stays_a_verb(sentence, expected):
    assert add_extra_diacritics(sentence, lang="pt-PT") == expected


@pytest.mark.parametrize("sentence, expected", [
    ("Quer um bom corte de cabelo?", "Quer um bom córte de cabelo?"),
    ("corte de recursos humanos", "córte de recursos humanos"),
])
def test_corte_de_keeps_the_cut_reading(sentence, expected):
    assert add_extra_diacritics(sentence, lang="pt-PT") == expected


@pytest.mark.parametrize("sentence, expected", [
    ("Choro de cansaço.", "Chóro de cansaço."),
    ("Choro de desespero.", "Chóro de desespêro."),
    ("Choro de alívio.", "Chóro de alívio."),
    ("Choro de ciúmes.", "Chóro de ciúmes."),
    ("Choro de pânico.", "Chóro de pânico."),
    ("Choro de emoção.", "Chóro de emoção."),
    ("espeto de pau", "espêto de pau"),
    ("sopro de vento", "sôpro de vento"),
    ("corte de cabelo", "córte de cabelo"),
])
def test_state_noun_without_suffix_keeps_the_verb(sentence, expected):
    assert add_extra_diacritics(sentence, lang="pt-PT") == expected



@pytest.mark.parametrize("sentence, expected", [
    ("Sopro de alívio.", "Sôpro de alívio."),
])
def test_fixed_noun_head_before_a_state_noun(sentence, expected):
    assert add_extra_diacritics(sentence, lang="pt-PT") == expected


@pytest.mark.parametrize("sentence, expected", [
    ("Choro de emoção.", "Chóro de emoção."),
    ("Toco de ouvido.", "Tóco de ouvido."),
    ("Almoço de pé.", "Almóço de pé."),
    ("Olho de raiva para ele.", "Ólho de raiva para ele."),
    ("Acordo de susto.", "Acórdo de susto."),
])
def test_verb_before_de_and_a_state_noun_stays_a_verb(sentence, expected):
    assert add_extra_diacritics(sentence, lang="pt-PT") == expected
