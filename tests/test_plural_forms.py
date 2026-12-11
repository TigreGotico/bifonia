"""The plural of a noun pair in -a or -e gets the reading of its sense."""
import importlib.util
from pathlib import Path

import pytest

from bifonia import (
    AMBIGUOUS_WORDS, HOMOGRAPHS, add_extra_diacritics, disambiguate, guess_pos, guess_sense,
    is_ambiguous, tokenize,
)

ROOT = Path(__file__).resolve().parent.parent
GENERATED_FORMS = 12
GENERATED_ROWS = 28


@pytest.fixture(scope="module")
def gen():
    spec = importlib.util.spec_from_file_location("gen_plural_forms", ROOT / "scripts" / "gen_plural_forms.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _sense(sentence, word):
    words = tokenize(sentence)
    return guess_sense(words, [w.strip(".,") for w in words].index(word))


# The reading of the plural is the reading of the singular in the same frame.
@pytest.mark.parametrize("plural, singular, plural_text, singular_text", [
    ("bolas", "bola", "As bolas são azuis.", "A bola é azul."),
    ("bolas", "bola", "As bolas de pão no forno.", "A bola de pão no forno."),
    ("formas", "forma", "As formas do bolo.", "A forma do bolo."),
    ("formas", "forma", "As formas de bolo no forno.", "A forma de bolo no forno."),
    ("cortes", "corte", "Os cortes de carne.", "O corte de carne."),
    ("cortes", "corte", "As cortes de Lisboa.", "A corte de Lisboa."),
    ("sedes", "sede", "As sedes das empresas.", "A sede da empresa."),
    ("sedes", "sede", "As sedes de poder.", "A sede de poder."),
])
def test_the_plural_takes_the_sense_of_the_singular_in_the_same_frame(plural, singular, plural_text, singular_text):
    assert _sense(plural_text, plural) == _sense(singular_text, singular)


@pytest.mark.parametrize("sentence, plural, sense, mark", [
    ("As bolas são azuis.", "bolas", "ball", "bólas"),
    ("As formas do bolo.", "formas", "shape", "fórmas"),
    ("Os cortes de carne.", "cortes", "cut", "córtes"),
    ("As formas de bolo no forno.", "formas", "mould", "fôrmas"),
    ("As bolas de pão no forno.", "bolas", "loaf", "bôlas"),
])
def test_the_plural_is_written_with_the_mark_of_its_sense(sentence, plural, sense, mark):
    assert _sense(sentence, plural) == sense
    assert mark in add_extra_diacritics(sentence).split()


def test_the_plural_ipa_is_the_singular_ipa_and_the_plural_ending():
    words = tokenize("As bolas de pão no forno.")
    assert disambiguate(words, 1) == HOMOGRAPHS["bola"]["loaf"] + "ʃ" == "ˈbolɐʃ"


def test_the_singular_readings_do_not_change():
    assert add_extra_diacritics("A bola é azul.") == "A bóla é azul."
    assert add_extra_diacritics("A forma do bolo.") == "A fórma do bolo."
    assert add_extra_diacritics("O corte de carne.") == "O córte de carne."


def test_a_close_o_plural_in_os_is_not_resolved_by_this_change():
    assert add_extra_diacritics("Os molhos de tomate.") == "Os molhos de tomate."
    assert add_extra_diacritics("Os jogos de hoje.") == "Os jogos de hoje."
    assert not is_ambiguous("molhos") and not is_ambiguous("jogos")


def test_a_plural_that_is_a_headword_keeps_its_rows(gen):
    heads = {r["word"] for r in gen.read_roster()}
    assert {"pesas", "olhas", "soltas"} <= heads
    assert not {"pesas", "olhas", "soltas"} & {r["word"] for r in gen.generate(gen.read_roster())}
    assert HOMOGRAPHS["pesas"]["weights"] == "ˈpezɐʃ"


def test_a_verb_only_sense_does_not_go_to_the_plural():
    assert "add" not in HOMOGRAPHS["somas"] and "force" not in HOMOGRAPHS["forças"]
    assert set(HOMOGRAPHS["somas"]) == {"sum"}


def test_a_plural_that_reads_as_a_verb_form_is_left_unmarked():
    sentence = "Tu somas os valores."
    assert guess_sense(tokenize(sentence), 1) is None
    assert add_extra_diacritics(sentence) == sentence


def test_the_demonstrative_estes_is_not_a_plural_headword():
    assert "estes" not in AMBIGUOUS_WORDS


def test_the_lect_override_of_the_singular_reaches_the_plural():
    assert add_extra_diacritics("As somas são grandes.", "pt-BR") == "As sômas são grandes."


def test_the_plural_of_a_noun_follows_the_class_of_the_singular_frame():
    assert guess_pos(tokenize("As bolas são azuis."), 1) == guess_pos(tokenize("A bola é azul."), 1)


def test_the_generated_table_is_pinned(gen):
    rows = gen.generate(gen.read_roster())
    assert len(rows) == GENERATED_ROWS
    assert len({r["word"] for r in rows}) == GENERATED_FORMS


def test_the_table_equals_the_script_output(gen):
    assert gen.TABLE.read_text(encoding="utf-8") == gen.render(gen.generate(gen.read_roster()))


def test_the_check_option_exits_zero(gen, monkeypatch):
    monkeypatch.setattr("sys.argv", ["gen_plural_forms.py", "--check"])
    assert gen.main() == 0
