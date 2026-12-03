"""«de molho» (soaking, resting) reads closed like the sauce; «molho de chaves» stays open."""
import pytest

from bifonia import add_extra_diacritics


@pytest.mark.parametrize("sentence, expected", [
    ("O bacalhau ficou várias horas de molho.", "O bacalhau ficou várias horas de môlho."),
    ("Pôs a roupa de molho.", "Pôs a roupa de môlho."),
    ("Fiquei de molho em casa.", "Fiquei de môlho em casa."),
    ("um molho de chaves", "um mólho de chaves"),
])
def test_de_molho_is_closed_and_bundle_stays_open(sentence, expected):
    assert add_extra_diacritics(sentence) == expected
