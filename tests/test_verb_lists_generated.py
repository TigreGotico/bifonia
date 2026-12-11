"""The verb-form word lists equal the output of scripts/gen_verb_lists.py."""
import importlib.util
from pathlib import Path

import pytest

from bifonia import guess_sense, tokenize

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "gen_verb_lists.py"


@pytest.fixture(scope="module")
def gen():
    spec = importlib.util.spec_from_file_location("gen_verb_lists", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _specs(gen):
    return sorted(p.stem for p in gen.SPECS.glob("*.lemmas"))


def test_every_committed_list_equals_its_generated_output(gen):
    refused = gen.refused_forms()
    stale = [n for n in _specs(gen)
             if (gen.LOCALE / f"{n}.voc").read_text(encoding="utf-8")
             != gen.render(n, gen.generate(n, refused)[0])]
    assert stale == []


def test_the_check_option_exits_zero(gen, monkeypatch):
    monkeypatch.setattr("sys.argv", ["gen_verb_lists.py", "--check"])
    assert gen.main() == 0


def test_a_generated_list_holds_a_form_the_hand_list_lacked(gen):
    terms, _ = gen.generate("colher_aspect_verbs", gen.refused_forms())
    assert "ficámos" in terms and "estivéramos" in terms


def test_a_roster_word_is_refused_unless_the_spec_lists_it_as_extra(gen):
    terms, refused = gen.generate("colher_control_verbs", gen.refused_forms())
    assert "começo" in terms  # extra: the hand list had it
    forms, kept_out = gen.generate("aux_verbs", gen.refused_forms())
    assert "fora" in kept_out and "fora" not in forms
    assert kept_out["fora"] == "roster word"


def test_a_noun_form_is_refused(gen):
    forms, kept_out = gen.generate("head_verbs", gen.refused_forms())
    assert "meta" in kept_out and "meta" not in forms


def test_a_cell_filter_keeps_only_its_cells(gen):
    terms, _ = gen.generate("de_governing_verbs", gen.refused_forms())
    assert "gosto" in terms and "gostava" not in terms


NOUN_FORMS = ("bateria", "baterias", "metais", "andares", "aparente", "porão", "mudas",
              "passarão", "pega", "pegas", "foras", "pomos")


@pytest.mark.parametrize("sentence", [
    "A bateria da tola avariou ontem.",
    "A bateria daquela tola é nova.",
    "Os andares da tola estão limpos.",
    "Os metais da tola brilham.",
])
def test_a_noun_form_before_tola_does_not_make_it_the_head(sentence):
    toks = tokenize(sentence.lower())
    assert guess_sense(toks, toks.index("tola")) == "foolish"


def test_no_generated_list_holds_a_noun_form_unless_its_extra_section_does(gen):
    for spec in sorted(gen.SPECS.glob("*.lemmas")):
        extras = set(gen.parse_spec(spec)[1])
        terms = set(gen.read_terms(gen.LOCALE / f"{spec.stem}.voc"))
        assert (terms & set(NOUN_FORMS)) - extras == set(), spec.stem


def _read(sentence, word="tola"):
    toks = tokenize(sentence.lower())
    return guess_sense(toks, toks.index(word) if word in toks else next(
        i for i, t in enumerate(toks) if t.strip(".,;:!?") == word))


@pytest.mark.parametrize("sentence", [
    "As andas da tola partiram-se.",
    "O coço da tola não pára.",
])
def test_a_noun_form_that_the_lexicon_misses_does_not_make_tola_the_head(sentence):
    assert _read(sentence) == "foolish"


@pytest.mark.parametrize("sentence", ["Ele coça a tola.", "Não perca a tola."])
def test_the_verb_reading_of_coca_and_perca_makes_tola_the_head(sentence):
    assert _read(sentence) == "head"


@pytest.mark.xfail(strict=True, reason="a cue verb after an article is a noun: the tola rule "
                                       "does not check it")
@pytest.mark.parametrize("sentence", [
    "A coça da tola foi enorme.",
    "A perca da tola morreu no aquário.",
    "Uma perca e a tola pescaram juntas.",
])
def test_the_nouns_coca_and_perca_before_tola_read_as_the_head(sentence):
    assert _read(sentence) == "foolish"


def test_no_generated_list_holds_the_second_round_noun_forms_unless_its_extra_section_does(gen):
    for spec in sorted(gen.SPECS.glob("*.lemmas")):
        extras = set(gen.parse_spec(spec)[1])
        terms = set(gen.read_terms(gen.LOCALE / f"{spec.stem}.voc"))
        assert (terms & {"andas", "coço", "aparentes", "sais", "dais"}) - extras == set(), spec.stem
