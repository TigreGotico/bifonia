"""A bare noun/1sg-verb homograph in expository text takes the noun reading (#131).

The single weak cue of a bare 1sg form does not flip the noun. A clause start,
"só", or a first- or second-person word keeps the verb reading.
"""
import pytest

from bifonia import guess_sense, tokenize


def _sense(sentence, word):
    words = tokenize(sentence)
    idx = next(i for i, w in enumerate(words) if w.strip(".,;:!?") == word)
    return guess_sense(words, idx)


@pytest.mark.parametrize("sentence, word, expected", [
    ("Foi uma piada de mau gosto.", "gosto", "taste"),
    ("O plano exige menos peso e mais força nas pernas.", "peso", "weight"),
    ("O primeiro esboço da obra perdeu-se.", "esboço", "sketch"),
    ("O ciclo de auto reforço aumenta a evaporação.", "reforço", "reinforcement"),
    ("Agora tudo que sobrou por você é desprezo.", "desprezo", "contempt"),
])
def test_noun_reading_without_strong_cue(sentence, word, expected):
    assert _sense(sentence, word) == expected


@pytest.mark.parametrize("sentence, word, expected", [
    ("Gosto de café.", "gosto", "like"),
    ("Só sossego depois de saber que chegaste bem.", "sossego", "soothe"),
    ("Então apenas sobro eu.", "sobro", "be_left_over"),
])
def test_verb_reading_in_speech(sentence, word, expected):
    assert _sense(sentence, word) == expected


@pytest.mark.parametrize("sentence, word, expected", [
    ("Hoje apelo à calma.", "apelo", "call_out"),
    ("Amanhã gosto de ir.", "gosto", "like"),
    ("Ainda hoje olho para trás.", "olho", "look"),
    ("A seguir troco o pneu.", "troco", "exchange"),
    ("Ele disse que hoje sossego.", "sossego", "soothe"),
    ("Hoje almoço com a Maria.", "almoço", "dine"),
    ("Hoje jogo melhor.", "jogo", "play"),
    ("Hoje jogo pior.", "jogo", "play"),
    ("Hoje troco melhor.", "troco", "exchange"),
    ("Hoje almoço melhor.", "almoço", "dine"),
    ("Hoje olho melhor.", "olho", "look"),
])
def test_verb_reading_after_opening_time_adverb(sentence, word, expected):
    assert _sense(sentence, word) == expected


@pytest.mark.parametrize("sentence, word, expected", [
    ("Hoje jogo é às oito.", "jogo", "game"),
    ("Ontem jogo foi adiado.", "jogo", "game"),
    ("Amanhã almoço é às duas.", "almoço", "lunch"),
    ("Hoje esforço físico é raro.", "esforço", "effort"),
    ("Logo apelo popular surgiu.", "apelo", "appeal"),
    ("Agora governo novo toma posse.", "governo", "government"),
    ("Ele disse que amanhã jogo começa cedo.", "jogo", "game"),
])
def test_noun_subject_after_opening_time_adverb(sentence, word, expected):
    """A copula, a finite verb or an adjective after the word marks a bare subject noun (#138)."""
    assert _sense(sentence, word) == expected


@pytest.mark.parametrize("sentence, word, expected", [
    ("Você sabe que gosto de ler.", "gosto", "like"),
    ("Você sabe porque gosto de ler.", "gosto", "like"),
    ("Vocês sabem porque olho para trás.", "olho", "look"),
])
def test_verb_reading_addressed_to_voce(sentence, word, expected):
    assert _sense(sentence, word) == expected
