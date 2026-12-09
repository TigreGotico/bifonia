"""Positive evidence for the finite-verb reading of a noun/verb homograph.

On a bare word the noun is the dominant reading, so the verb needs a direct cue:
a first-person subject, a clitic after the word, or a pre-verbal adverb or time
phrase with a verb complement after the word. A cue that cannot tell a noun from a verb is
left out; the word then stays bare.
"""

from bifonia.data import DET, QUANT
from bifonia.text import strip_punct as _strip
from bifonia.vocab import voc
from bifonia.context import _FUNC_WORDS, _COPULA, _ENCLITICS, _next, _next2, _prev, _prev2
from bifonia.data import AUX_VERBS

PUNCT = ".,;:!?"
DE_FORMS = {"de", "do", "da", "dos", "das"}
_STRONG = voc("verb_adverbs_strong")
_EU_ADVERBS = voc("verb_eu_adverbs")
_PRE_GAP = voc("verb_pre_gap")
_TIME_UNITS = voc("verb_time_units")
_NEGATED_BARE_OBJECT = voc("verb_negated_bare_object")
_STRICT = voc("verb_complement_preps") | voc("verb_complement_pronouns") | DET | QUANT
_ARTICLES_ONLY = {"o", "a", "os", "as", "um", "uma", "uns", "umas"}
_CLITICS = {"me", "te", "se", "o", "a", "os", "as", "lhe", "lhes", "nos", "vos"}
_NP_BLOCK = (DET | QUANT | {"de", "em", "por", "para", "com", "sem", "até", "desde", "entre",
                            "pelo", "pela", "pelos", "pelas"}) - {"às", "à"}
_NOT_COMPLEMENT = DE_FORMS | {"e", "ou", "mas", "porque", "pois", "mais", "menos", "muito"} | _COPULA | AUX_VERBS
# "primeiro" is also an ordinal before a noun ("Primeiro jogo"): an article after it is a cue
# only when no infinitive follows the article ("Primeiro erro a evitar")
_ARTICLE_ONLY = {"primeiro"}
_INFINITIVE_END = ("ar", "er", "ir", "or")
_SENTENCE_END = ".!?:;"


def enclitic_after(words: list, idx: int) -> bool:
    """Return True when a hyphenated clitic follows ("apoio-as"); "bolo-rei" is a compound."""
    return _next(words, idx).startswith("-") and _next(words, idx)[1:] in _ENCLITICS


def complement_follows(words: list, idx: int, kind: str, tail: str = "") -> bool:
    """Return True when a token that a verb takes follows the word. *kind* "strict" takes an
    article, a quantifier, a clitic, a governed preposition or "que"; "loose" also takes a bare noun or an adjective (after "não").
    *tail* is the punctuation that the caller stripped off the word."""
    nxt = _next(words, idx)
    if not nxt or tail or words[idx][-1] in PUNCT or nxt in _NOT_COMPLEMENT:
        return False
    if nxt in _STRICT:
        return True
    return kind == "loose" and not nxt.startswith("-") and nxt not in _FUNC_WORDS and nxt.isalpha()


def _time_phrase(words: list, idx: int) -> bool:
    """Return True after "toda semana", "cada noite"."""
    return _prev(words, idx) in _TIME_UNITS and _prev2(words, idx) in {"toda", "todo", "todas", "todos", "cada"}


def _opens_clause(words: list, j: int) -> bool:
    """Return True when the adverb phrase that starts at *j* opens the clause."""
    while j > 0 and words[j - 1][-1] not in PUNCT and _strip(words[j - 1]) in {"às", "quase", "nem"}:
        j -= 1
    return j <= 0 or words[j - 1][-1] in PUNCT or _strip(words[j - 1]) in {"eu", "e", "mas", "que", "porque", "quando", "se"}


def adverb_cue(words: list, idx: int, tail: str = "") -> bool:
    """Return True when a pre-verbal adverb, a negative or a time phrase stands right
    before the word and a verb complement follows it: "Sempre bolo uma solução",
    "Não aposto dinheiro", "Toda semana rodo vários testes". An adverb inside a noun
    phrase ("o primeiro apoio") is no cue. Only "não" takes a bare noun as complement."""
    if idx == 0 or words[idx - 1][-1] in PUNCT:
        return False
    prev_word = _prev(words, idx)
    if prev_word in _STRONG:
        if _prev2(words, idx) in _NP_BLOCK:
            return False
        if not _opens_clause(words, idx - 1):
            return False
        if prev_word in _ARTICLE_ONLY:
            after = _next2(words, idx)
            # "um ano depois": the article starts a time phrase, not an object
            return _next(words, idx) in (_ARTICLES_ONLY | _CLITICS) - {"a"} and not after.endswith(_INFINITIVE_END) \
                and not (_next(words, idx) in {"um", "uma", "uns", "umas"} and after in _TIME_UNITS) \
                and complement_follows(words, idx, "strict", tail)
        loose = prev_word == "não" and _strip(words[idx]).lower() in _NEGATED_BARE_OBJECT
        return complement_follows(words, idx, "loose" if loose else "strict", tail)
    return _time_phrase(words, idx) and _opens_clause(words, idx - 2) and complement_follows(words, idx, "strict", tail)


def first_person_eu(words: list, idx: int) -> bool:
    """Return True when "eu" stands before the word with only clitics and adverbs between
    ("Fui eu o apoio" is a noun). The adverbs of `verb_pre_gap.voc` need nothing after the
    word; "já", "só", "até" and "mesmo" need a complement ("Eu até bolo fiz" is a noun)."""
    j = idx - 1
    weak = False
    while j >= 0 and words[j][-1] not in PUNCT and (_strip(words[j]) in _PRE_GAP or _strip(words[j]) in _EU_ADVERBS):
        weak |= _strip(words[j]) in _EU_ADVERBS and _strip(words[j]) not in _PRE_GAP
        j -= 1
    return j >= 0 and _strip(words[j]) == "eu" and words[j][-1] not in PUNCT \
        and _prev(words, j) not in _COPULA and (not weak or complement_follows(words, idx, "strict"))


def first_person(words: list, idx: int, clause_initial: bool, extra_start: frozenset = frozenset()) -> bool:
    """Return True for the 1sg verb: "eu" before the word, an enclitic after it, a pre-verbal
    adverb cue, or, when *clause_initial* is set, a clause-initial word that an object
    follows."""
    if enclitic_after(words, idx) or first_person_eu(words, idx) or adverb_cue(words, idx):
        return True
    j = idx - 1
    while j >= 0 and words[j][-1] not in PUNCT and _strip(words[j]) in _PRE_GAP:
        j -= 1
    starts = j < 0 or words[j][-1] in _SENTENCE_END
    return clause_initial and starts and _next(words, idx) in _OBJECT_START | extra_start


_OBJECT_START = voc("verb_object_start")
