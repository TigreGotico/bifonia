import pytest

from bifonia import guess_sense, tokenize

CASES = [
    ("O João foi para à Sede .", "para"),
    ("Morreu de sede no deserto.", "sede"),
    ("Ela provou o molho de tomate.", "molho"),
]


@pytest.mark.parametrize("sentence,target", CASES)
def test_empty_pos_falls_back_to_guessed_pos(sentence, target):
    words = tokenize(sentence)
    idx = words.index(target)
    assert guess_sense(words, idx, pos="") == guess_sense(words, idx)
