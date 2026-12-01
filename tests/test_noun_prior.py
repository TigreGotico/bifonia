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
