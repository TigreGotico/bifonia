"""A word outside the homograph roster gets no sense and no class (issue #136).

ABL, Formulário Ortográfico 1943, Obs. 2.ª: only the infinitive and future
subjunctive "colhêr" clash with the noun "colher" (open e); "não levam acento
gráfico as outras pessoas daquele modo e tempo, em virtude da inexistência de
formas cujo timbre da vogal tônica seja aberto". So "colho" and "colhe" are not
heterophonic homographs, and "colher" keeps its two readings (kuˈʎeɾ harvest,
kuˈʎɛɾ spoon).
"""
import pytest

from bifonia import (add_extra_diacritics, disambiguate, guess_pos, guess_sense,
                     is_ambiguous, tokenize)


@pytest.mark.parametrize("sentence, idx", [
    ("Eu colho flores no jardim.", 1),
    ("Ele colhe flores no jardim.", 1),
])
def test_colho_colhe_have_no_sense(sentence, idx):
    words = tokenize(sentence)
    assert not is_ambiguous(words[idx])
    assert guess_sense(words, idx) is None
    assert guess_pos(words, idx) is None
    assert add_extra_diacritics(sentence) == sentence
    with pytest.raises(ValueError):
        disambiguate(words, idx)


def test_colher_keeps_both_readings():
    assert disambiguate(tokenize("Mexe a sopa com a colher de pau."), 5) == "kuˈʎɛɾ"
    assert disambiguate(tokenize("Vamos colher as uvas amanhã."), 1) == "kuˈʎeɾ"
