"""A sentence-initial roster word that heads a noun phrase, not a 1sg verb.

"Jogo do Flamengo", "Começo de ano com descontos" and "Conforto e mais praticidade" open
with a noun, while "Gosto do Flamengo" and "Jogo e ganho sempre" open with a verb.
"""

from bifonia.context import _ARTICLES, _is_verb_form, _next, _next2
from bifonia.text import strip_punct as _strip
from bifonia.vocab import voc

_DE_FORMS = {"de", "do", "da", "dos", "das"}
_INITIAL_NOUNS = voc("initial_nouns")
# a word before the second noun after "e" that opens a noun phrase, not a clause ("mais praticidade")
_NOUN_FILLERS = {"mais", "muito", "muita", "muitos", "muitas"}
_NOUN_SUFFIXES = ("dade", "ção", "ções", "são", "sões", "mento", "mentos", "agem", "eza", "ismo", "ência",
                  "ância", "ura", "ez")


def _noun_after_e(words: list, idx: int) -> bool:
    """Return True when the phrase after "e" is a noun: a filler shows it, or the word ends
    like a noun ("qualidade", "emoção"). A de-form after the word does not: "cuido da casa"."""
    j = idx + 2
    filler = False
    while j < len(words) and _strip(words[j]) in _NOUN_FILLERS | _ARTICLES:
        filler |= _strip(words[j]) in _NOUN_FILLERS
        j += 1
    if j >= len(words):
        return False
    second = _strip(words[j])
    if _is_verb_form(second):
        return False
    return filler or second.endswith(_NOUN_SUFFIXES)


def initial_noun_head(words: list, idx: int) -> bool:
    """Return True for the first word of a sentence that heads a noun phrase: a word of
    `initial_nouns.voc` before do/da/dos/das ("Jogo do Flamengo"; not before "do que", a clause,
    and "de" itself is read by the noun rules), or before "e" and a noun phrase ("Gosto e
    qualidade em cada detalhe")."""
    word = _strip(words[idx])
    if idx != 0 or words[0][-1] in ",;:":
        return False
    nxt = _next(words, idx)
    if nxt in _DE_FORMS:
        return nxt != "de" and word in _INITIAL_NOUNS and _next2(words, idx) != "que"
    return nxt == "e" and _noun_after_e(words, idx)
