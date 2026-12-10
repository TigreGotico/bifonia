"""The verb apoio has an open stressed vowel in Portugal (Wiktionary pt-IPA apó*io); the noun is closed."""
from bifonia import add_extra_diacritics, disambiguate, tokenize


def _ipa(sentence):
    words = tokenize(sentence)
    return disambiguate(words, next(i for i, w in enumerate(words) if w.lower() == "apoio"))


def test_verb_reads_open_in_portugal():
    assert _ipa("Eu apoio a proposta.") == "ɐˈpɔju"
    assert add_extra_diacritics("Eu apoio a proposta.") == "Eu apóio a proposta."


def test_noun_reads_closed_in_portugal():
    assert _ipa("O apoio chegou.") == "ɐˈpoju"
    assert add_extra_diacritics("O apoio chegou.") == "O apoio chegou."
