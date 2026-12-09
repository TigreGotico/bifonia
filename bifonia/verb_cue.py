"""Positive evidence for the finite-verb reading of a noun/verb homograph.

On a bare word the noun is the dominant reading, so the verb needs a direct cue:
a first-person subject, a clitic after the word, or a pre-verbal adverb or time
phrase with a verb complement after the word.
"""

from bifonia.data import DET, QUANT
from bifonia.text import strip_punct as _strip
from bifonia.vocab import voc
from bifonia.noun_rules import _TER_COPULA
from bifonia.context import _FUNC_WORDS, _COPULA, _ENCLITICS, _is_verb_form, _next, _prev, _prev2
from bifonia.data import AUX_VERBS

PUNCT = ".,;:!?"
DE_FORMS = {"de", "do", "da", "dos", "das"}
_STRONG = voc("verb_adverbs_strong")
_WEAK = voc("verb_adverbs_weak")
_TIME_UNITS = voc("verb_time_units")
_COMPLEMENT = voc("verb_complement_preps") | voc("verb_complement_pronouns") | DET | QUANT
_CLITICS = {"me", "te", "se", "o", "a", "os", "as", "lhe", "lhes", "nos", "vos"}
_NP_BLOCK = (DET | QUANT | {"de", "em", "por", "para", "com", "sem", "até", "desde", "entre",
                            "pelo", "pela", "pelos", "pelas"}) - {"às", "à"}
# "primeiro" is also an ordinal before a noun ("Primeiro jogo"): only an article or a clitic after the word is a cue
_ARTICLE_ONLY = {"primeiro"}
_ARTICLES_ONLY = {"o", "a", "os", "as", "um", "uma", "uns", "umas"}
_NOT_COMPLEMENT = DE_FORMS | {"e", "ou", "mas", "porque", "pois", "mais", "menos", "muito"} | _COPULA | AUX_VERBS
_SUBJECT_OPENERS = {"o", "a", "os", "as", "um", "uma", "uns", "umas"}
_ADVERBIAL_STARTS = {"a", "à", "ao", "aos", "às", "no", "na", "nos", "nas", "num", "numa"}
_CLAUSE_OPENERS = {"antes", "depois", "após"}


def enclitic_after(words: list, idx: int) -> bool:
    """Return True when a hyphenated clitic follows ("apoio-as"); "bolo-rei" is a compound."""
    return _next(words, idx).startswith("-") and _next(words, idx)[1:] in _ENCLITICS


def complement_follows(words: list, idx: int, strict: bool, tail: str = "") -> bool:
    """Return True when a token that a verb takes follows the word: an article, a
    quantifier, a clitic, a governed preposition or "que". With *strict* unset a
    bare noun or a plural also counts. *tail* is the punctuation that the caller stripped
    off the word."""
    nxt = _next(words, idx)
    if not nxt or tail or words[idx][-1] in PUNCT or nxt in _NOT_COMPLEMENT:
        return False
    if nxt in _COMPLEMENT:
        return True
    if nxt.startswith("-") or nxt in _FUNC_WORDS:
        return False
    return nxt.endswith("s") and len(nxt) > 3 or not strict and nxt.isalpha()


def _time_phrase(words: list, idx: int) -> bool:
    """Return True after "toda semana", "cada noite", or an opening "antes de dormir" /
    "depois do banho"."""
    if _prev(words, idx) in _TIME_UNITS and _prev2(words, idx) in {"toda", "todo", "todas", "todos", "cada"}:
        return True
    return idx >= 3 and _prev2(words, idx) in DE_FORMS | {"ao", "à"} \
        and _strip(words[idx - 3]) in _CLAUSE_OPENERS and (idx == 3 or words[idx - 4][-1] in PUNCT) \
        and _prev(words, idx) not in DET | QUANT


def adverb_cue(words: list, idx: int, tail: str = "") -> bool:
    """Return True when a pre-verbal adverb, a negative or a time phrase stands right
    before the word and a verb complement follows it: "Sempre bolo uma solução",
    "Não aposto dinheiro", "Toda semana rodo vários testes". An adverb inside a noun
    phrase ("o primeiro apoio") is no cue."""
    if idx == 0 or words[idx - 1][-1] in PUNCT:
        return False
    prev_word = _prev(words, idx)
    if prev_word in _STRONG or prev_word in _WEAK:
        if _prev2(words, idx) in _NP_BLOCK:
            return False
        # after a finite verb a weak adverb stands before a noun ("Teve até bolo")
        if prev_word in _WEAK and idx > 1 and words[idx - 2][-1] not in PUNCT:
            return False
        if prev_word in _ARTICLE_ONLY:
            return _next(words, idx) in _ARTICLES_ONLY | _CLITICS and complement_follows(words, idx, True, tail)
        return complement_follows(words, idx, prev_word in _WEAK, tail)
    return _time_phrase(words, idx) and complement_follows(words, idx, False, tail)


def _before_gap(words: list, idx: int):
    """Return (j, weak): the index of the first token before *idx* that is no clitic or
    adverb of the pre-verbal gap, and whether a weak adverb stands in the gap."""
    j = idx - 1
    weak = False
    while j >= 0 and words[j][-1] not in PUNCT and (
            _strip(words[j]) in _CLITICS or _strip(words[j]) in _STRONG or _strip(words[j]) in _WEAK):
        weak |= _strip(words[j]) in _WEAK
        j -= 1
    return j, weak


def first_person_eu(words: list, idx: int) -> bool:
    """Return True when "eu" stands before the word with only clitics and adverbs between
    ("Fui eu o apoio" is a noun; "Eu até bolo fiz" is a noun, a weak adverb needs a complement)."""
    j, weak = _before_gap(words, idx)
    return j >= 0 and _strip(words[j]) == "eu" and words[j][-1] not in PUNCT \
        and _prev(words, j) not in _COPULA and (not weak or complement_follows(words, idx, strict=True))


def third_person(words: list, idx: int) -> bool:
    """Return True for a 3sg verb after a short subject phrase: an article opens the clause, at
    most two more tokens stand before the word, none of them a preposition or a verb form, and an
    article or quantifier follows the word ("O vento forte força as janelas")."""
    start = idx
    while start > 0 and words[start - 1][-1] not in ".!?:;":
        start -= 1
    prev_word = _prev(words, idx)
    subject = [_strip(w) for w in words[start:idx]]
    return start < idx and idx - start <= 3 and subject[0] in _SUBJECT_OPENERS and prev_word not in _NP_BLOCK \
        and not any(w in _TER_COPULA | AUX_VERBS | DE_FORMS or _is_verb_form(w) for w in subject) \
        and _next(words, idx) in (DET | QUANT) - DE_FORMS - _ADVERBIAL_STARTS \
        and words[idx][-1] not in PUNCT


def first_person(words: list, idx: int, clause_initial: bool, extra_start: frozenset = frozenset()) -> bool:
    """Return True for the 1sg verb: "eu" before the word, an enclitic after it, a pre-verbal
    adverb cue, or, when *clause_initial* is set, a clause-initial word that an object
    follows."""
    if enclitic_after(words, idx) or first_person_eu(words, idx) or adverb_cue(words, idx):
        return True
    j, _ = _before_gap(words, idx)
    starts = j < 0 or words[j][-1] in ".!?:;"
    return clause_initial and starts and _next(words, idx) in _OBJECT_START | extra_start


_OBJECT_START = voc("verb_object_start")
