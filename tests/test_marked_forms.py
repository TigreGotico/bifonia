"""Tests for the public ``marked_forms()`` table (issue #229)."""

import bifonia
from bifonia import marked_forms


def test_marked_forms_is_a_frozenset_of_pairs():
    forms = marked_forms()
    assert isinstance(forms, frozenset)
    assert forms
    for word, form in forms:
        assert isinstance(word, str) and word
        assert isinstance(form, str) and form
        assert word != form


def test_marked_forms_has_both_marks_of_a_homograph():
    forms = marked_forms()
    assert ("sede", "séde") in forms
    assert ("sede", "sêde") in forms
    assert ("para", "pára") in forms


def test_marked_forms_has_the_corte_pair():
    forms = marked_forms()
    assert ("corte", "córte") in forms
    assert ("corte", "côrte") in forms


def test_marked_forms_matches_the_private_table():
    expected = {
        (word, form) for (word, _sense), form in bifonia._DIACRITIZED.items()
    }
    assert marked_forms() == expected
    assert len(marked_forms()) == 342
    assert "marked_forms" in bifonia.__all__
