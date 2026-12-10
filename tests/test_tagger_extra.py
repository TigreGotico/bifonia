"""The optional tugatagger POS hint of add_extra_diacritics."""
import sys

import pytest

import bifonia
from bifonia import _postags, add_extra_diacritics

# (sentence, marked sentence). The gold sense of each word is the Wikipedia/web
# label of TigreGotico/bifonia-pt-homographs-wild; the mark is the one that
# bifonia's _DIACRITIZED table writes for that sense. The bare rules read the
# open (verb) vowel in each, because the noun reading has no context cue there.
TAG_DECIDES = [
    ("Os sintomas mais comuns são emagrecimento, choro constante e manchas roxas no céu da boca.",
     "Os sintomas mais comuns são emagrecimento, chôro constante e manchas roxas no céu da boca."),
    ("Lá eles viveram na antiga Mansão do Governador com um considerável conforto.",
     "Lá eles viveram na antiga Mansão do Governador com um considerável confôrto."),
]


class _Stub:
    def __init__(self, pairs):
        self.pairs = pairs

    def tag(self, sentence):
        return self.pairs


@pytest.fixture(autouse=True)
def _fresh_default_tagger():
    bifonia._default_tagger.cache_clear()
    yield
    bifonia._default_tagger.cache_clear()


@pytest.mark.parametrize("sentence, marked", TAG_DECIDES)
def test_tag_decides_reading(sentence, marked):
    assert add_extra_diacritics(sentence, tagger=True) == marked


@pytest.mark.parametrize("sentence, marked", TAG_DECIDES)
def test_no_tagging_is_the_default(sentence, marked):
    assert add_extra_diacritics(sentence) == add_extra_diacritics(sentence, tagger=False)
    assert add_extra_diacritics(sentence) != marked


def test_missing_extra_gives_the_untagged_output(monkeypatch):
    monkeypatch.setitem(sys.modules, "tugatagger", None)
    for sentence, _ in TAG_DECIDES:
        assert add_extra_diacritics(sentence, tagger=True) == add_extra_diacritics(sentence, tagger=False)


def test_caller_tagger_instance_is_used():
    sentence = "O governo aprova o orçamento."
    noun = _Stub([("O", "DET"), ("governo", "NOUN"), ("aprova", "VERB"), ("o", "DET"),
                  ("orçamento", "NOUN"), (".", "PUNCT")])
    verb = _Stub([("O", "DET"), ("governo", "VERB"), ("aprova", "VERB"), ("o", "DET"),
                  ("orçamento", "NOUN"), (".", "PUNCT")])
    assert add_extra_diacritics(sentence, tagger=noun) == "O govêrno aprova o orçamento."
    assert add_extra_diacritics(sentence, tagger=verb) == "O govérno aprova o orçamento."


def test_tags_align_to_words_by_characters():
    sentence = "Vou-me, já."
    stub = _Stub([("Vou", "VERB"), ("-", "PUNCT"), ("me", "PRON"), (",", "PUNCT"), ("já", "ADV"), (".", "PUNCT")])
    assert _postags(sentence, stub) == ["VERB", "PRON", "ADV"]
    merged = _Stub([("Vou-me", "VERB"), ("já", "ADV")])
    assert _postags(sentence, merged) == [None, None, "ADV"]


def test_sentence_is_tagged_once():
    calls = []

    class Counting(_Stub):
        def tag(self, sentence):
            calls.append(sentence)
            return super().tag(sentence)

    add_extra_diacritics("O jogo e o choro e o gosto.", tagger=Counting([]))
    assert len(calls) == 1


def test_clause_initial_tag_is_ignored():
    sentence = "Gelo os pratos antes do verão."
    noun = _Stub([("Gelo", "NOUN"), ("os", "DET"), ("pratos", "NOUN"), ("antes", "ADV"), ("do", "ADP"),
                  ("verão", "NOUN"), (".", "PUNCT")])
    assert add_extra_diacritics(sentence, tagger=noun) == add_extra_diacritics(sentence)


def test_adposition_tag_is_ignored():
    sentence = "O gato tem pelo macio."
    adp = _Stub([("O", "DET"), ("gato", "NOUN"), ("tem", "VERB"), ("pelo", "ADP"), ("macio", "ADJ"),
                 (".", "PUNCT")])
    assert add_extra_diacritics(sentence, tagger=adp) == add_extra_diacritics(sentence)
