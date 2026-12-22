"""The optional tugatagger POS tag of add_extra_diacritics, asked only where the rules are unsure."""
import sys

import pytest

import bifonia
from bifonia import _postags, add_extra_diacritics, is_ambiguous, sense_is_sure, tokenize
from bifonia.scoring import pos_with_evidence


class _Stub:
    """Tag every word with one UPOS tag, and count the calls."""

    def __init__(self, upos):
        self.upos, self.calls = upos, 0

    def tag(self, sentence):
        self.calls += 1
        return [(word.strip(".,"), self.upos) for word in sentence.split()]


@pytest.fixture(autouse=True)
def _fresh_default_tagger():
    bifonia._default_tagger.cache_clear()
    yield
    bifonia._default_tagger.cache_clear()


def test_a_word_alone_is_unsure_and_the_tag_decides():
    assert not sense_is_sure(["jogo"], 0)
    assert add_extra_diacritics("Jogo") == "Jôgo"
    assert add_extra_diacritics("Jogo", tagger=_Stub("VERB")) == "Jógo"


@pytest.mark.parametrize("sentence, upos, marked", [
    ("Jogo e choro", "NOUN", "Jógo e chôro"),
    ("O jogo acabou.", "VERB", "O jôgo acabou."),
])
def test_a_tag_does_not_override_a_rule(sentence, upos, marked):
    tagger = _Stub(upos)
    words = tokenize(sentence)
    assert all(sense_is_sure(words, i) for i, word in enumerate(words) if is_ambiguous(word))
    assert add_extra_diacritics(sentence, tagger=tagger) == marked
    assert tagger.calls == 0


def test_a_frequency_prior_alone_is_not_sure():
    words = tokenize("Sim, gosto")
    assert pos_with_evidence(words, 1) == ("NOUN", True)
    assert pos_with_evidence(words, 1, priors=False) == ("NOUN", False)
    assert not sense_is_sure(words, 1)


def test_senses_of_one_pos_with_one_pronunciation_need_only_the_pos():
    # "jogo" has two noun senses, game and at_stake, both closed.
    assert sense_is_sure(tokenize("O jogo acabou."), 1)


def test_a_word_that_is_no_homograph_is_not_sure():
    assert not sense_is_sure(["mesa"], 0)


def test_sentence_is_tagged_once():
    tagger = _Stub("VERB")
    assert add_extra_diacritics("Talvez gosto e talvez jogo.", tagger=tagger) == "Talvez gósto e talvez jógo."
    assert tagger.calls == 1


def test_true_uses_tugatagger(monkeypatch):
    seen = []

    class Fake(_Stub):
        def __init__(self, engine):
            seen.append(engine)
            super().__init__("VERB")

    monkeypatch.setitem(sys.modules, "tugatagger", type(sys)("tugatagger"))
    monkeypatch.setattr(sys.modules["tugatagger"], "TugaTagger", Fake, raising=False)
    assert add_extra_diacritics("Jogo", tagger=True) == "Jógo"
    assert seen == ["rules"]


def test_missing_extra_gives_the_untagged_output(monkeypatch):
    monkeypatch.setitem(sys.modules, "tugatagger", None)
    for sentence in ("Jogo", "Talvez gosto.", "O choro e o gosto."):
        assert add_extra_diacritics(sentence, tagger=True) == add_extra_diacritics(sentence)


def test_tags_align_to_words_by_characters():
    class Pairs:
        def __init__(self, pairs):
            self.pairs = pairs

        def tag(self, sentence):
            return self.pairs

    split = Pairs([("Vou", "VERB"), ("-", "PUNCT"), ("me", "PRON"), (",", "PUNCT"), ("já", "ADV"), (".", "PUNCT")])
    assert _postags("Vou-me, já.", split) == ["VERB", "PRON", "ADV"]
    assert _postags("Vou-me, já.", Pairs([("Vou-me", "VERB"), ("já", "ADV")])) == [None, None, "ADV"]


def test_true_runs_the_installed_tugatagger():
    """"choro" is the first person of "chorar" here (open vowel), and no rule is sure of it."""
    pytest.importorskip("tugatagger")
    sentence = "No chuveiro choro e a água leva as lágrimas."
    assert add_extra_diacritics(sentence) == sentence.replace("choro", "chôro")
    assert add_extra_diacritics(sentence, tagger=True) == sentence.replace("choro", "chóro")
