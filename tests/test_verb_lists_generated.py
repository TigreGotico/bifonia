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
