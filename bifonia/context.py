"""Wordlists, token-window helpers and sentence-shape tests shared by the POS scorers."""

from bifonia.data import ADJ_IPA, AUX_VERBS, DET, NUMERIC, PRON, QUANT, VERBS_IPA
from bifonia.text import looks_verb as _looks_verb, strip_punct as _strip
from bifonia.vocab import voc


# Wordlists live in locale/<lang>/*.voc (see vocab.py).
_ENCLITICS       = voc("enclitics")         # hyphen-attached enclitic clitics (verb host)
_COPULA          = voc("copula")            # copular/semi-copular verbs
_INTENSIFIERS    = voc("intensifiers")      # degree intensifiers (modify ADJ)
_TEMPORAL_CONJ   = voc("temporal_conj")     # quando/enquanto
_NEG_ADV         = voc("neg_adv")           # negation/frequency adverbs before finite verb
_PASSIVE_AUX     = voc("passive_aux")       # past/subjunctive of ser (passive)
_TRANS_VERB   = voc("trans_verbs")
_ADV_BRIDGE   = voc("adv_bridge")
_ARTICLES     = voc("articles")
_DE_CONTRACTIONS = voc("de_contractions")
_DEFERRAL_ADV = voc("deferral_adv")
_ADVERBIAL_DE = voc("adverbial_de")
_POST_VERB_ADVERBS = voc("post_verb_adverbs")
_EVALUATIVE_ADJ = voc("evaluative_adjectives")
_POR_CONTRACTIONS = voc("por_contractions")
_FUNC_EXTRA = voc("function_words")
_PRENOMINAL_ADJ = voc("prenominal_adj")  # adjectives that precede a noun head
_COMPLEMENT_PREPS = voc("complement_preps")  # prep + homograph = nominal complement
_COORDINATION = voc("coordination")          # e/ou/nem/como before → noun
_IRREGULAR_PARTICIPLES = voc("irregular_participles")
_PARTICIPLE_LOOKALIKES = voc("participle_lookalikes")
_PARTICIPLE_SFX = ("ado", "ido", "ada", "ida", "ados", "idos", "adas", "idas")
_PARTICIPLE_VOWELS = frozenset("aeiouáéíóúâêîôûãõ")
_FUNC_WORDS = DET | QUANT | PRON | AUX_VERBS | _FUNC_EXTRA
_LIST_NEXT_COORD = _COORDINATION - {"como"}
_DET_QUANT = DET | QUANT


def _prev(words: list, idx: int) -> str:
    return _strip(words[idx - 1]) if idx > 0 else ""


def _next(words: list, idx: int) -> str:
    return _strip(words[idx + 1]) if idx + 1 < len(words) else ""


def _prev2(words: list, idx: int) -> str:
    return _strip(words[idx - 2]) if idx > 1 else ""


def _next2(words: list, idx: int) -> str:
    return _strip(words[idx + 2]) if idx + 2 < len(words) else ""


def _left(words: list, idx: int, n: int) -> list:
    """Return the stripped tokens up to *n* places before *idx*, nearest first."""
    return [_strip(words[idx - k]) for k in range(1, n + 1) if idx - k >= 0]


def _right(words: list, idx: int, n: int) -> list:
    """Return the stripped tokens up to *n* places after *idx*, nearest first."""
    return [_strip(words[idx + k]) for k in range(1, n + 1) if idx + k < len(words)]


def _is_infinitive(word: str) -> bool:
    w = word.rstrip(".,;:!?")
    return w.endswith(("ar", "er", "ir"))


def _is_numeric(word: str) -> bool:
    """A digit string, optionally negative ("5", "-5"), or a cardinal number word.

    Tokens are split on punctuation, so "3,5" and "1.000" reach here as their
    digit groups.
    """
    return word.removeprefix("-").isdecimal() or word in NUMERIC


def _has_participle_ending(word: str) -> bool:
    """Return True for an -ado/-ido form whose suffix follows a consonant, so a
    name such as "samoeida" does not count."""
    return any(word.endswith(sfx) and len(word) > len(sfx) and word[-len(sfx) - 1] not in _PARTICIPLE_VOWELS
               for sfx in _PARTICIPLE_SFX)


def _is_participle(word: str) -> bool:
    """Return True when *word* looks like a past participle: an irregular one
    ("escrito", "aceite") or an -ado/-ido form ("decidido", "baseada",
    "construída"), but not a noun such as "lado" or "sábado"."""
    if word in _IRREGULAR_PARTICIPLES:
        return True
    stem = word.removesuffix("s")
    if stem in _PARTICIPLE_LOOKALIKES:
        return False
    return stem.endswith(("ado", "ada", "ido", "ida", "ído", "ída")) and len(stem) >= 4


def _is_verb_form(word: str) -> bool:
    return word in _COPULA or word in AUX_VERBS or _looks_verb(word)


_SPEAKER_MARKERS = voc("speaker_markers")
_LIST_COORD = {"e", "ou"}


def _list_items(words: list, idx: int) -> list:
    """Return the indexes of the one-word items of the list around *idx*."""
    items = []
    j = idx
    while j > 0 and (words[j - 1][-1] in ",;" or words[j - 1] in _LIST_COORD):
        j -= 2 if words[j - 1] in _LIST_COORD else 1
        if j < 0 or words[j] in _LIST_COORD:
            break
        items.append(j)
    j = idx
    while j + 1 < len(words) and (words[j][-1] in ",;" or words[j + 1] in _LIST_COORD):
        j += 2 if words[j + 1] in _LIST_COORD else 1
        if j >= len(words):
            break
        items.append(j)
    return items


def _finite_1sg(words: list, j: int) -> bool:
    """Return True for a bare 1sg present form: "-o" with no determiner before
    it, or a roster verb ("saio", "peço", "rogo")."""
    w = _strip(words[j])
    if w in VERBS_IPA:
        return True
    return (w.endswith("o") and not w.endswith(("ão", "ndo")) and w not in _FUNC_WORDS
            and not _has_participle_ending(w)
            and (j == 0 or _strip(words[j - 1]) not in _DET_QUANT))


def _list_item(words: list, idx: int) -> bool:
    """Return True for a word between list separators: a comma, a semicolon or
    "e"/"ou" before it, and "e"/"ou"/"nem", another comma or semicolon, or the
    sentence end after it ("cor, gosto, textura", "doce, amargo e azedo").
    A list with a 1sg verb as another item, or in first-person speech, lists
    verbs: "depois, almoço e saio", "eu acordo, almoço e jogo"."""
    if idx == 0 or words[idx - 1][-1] not in ",;" and words[idx - 1] not in _LIST_COORD:
        return False
    next_raw = words[idx + 1] if idx + 1 < len(words) else ""
    if next_raw and next_raw[-1] not in ",;" and next_raw not in _LIST_NEXT_COORD:
        return False
    if any(_strip(w) in _SPEAKER_MARKERS for w in words):
        return False
    # Adjectives in -o fill an adjective list ("doce, amargo, azedo"), so only
    # a roster verb marks a verb list there.
    if words[idx] in ADJ_IPA:
        return not any(_strip(words[j]) in VERBS_IPA for j in _list_items(words, idx))
    return not any(_finite_1sg(words, j) for j in _list_items(words, idx))


def list_head(words: list) -> bool:
    """Return True when the first word, with a comma or "e"/"ou" after it, opens a
    list of one-word items that ends the sentence and has no 1sg verb: "Almoço,
    jantar e ceia.", "Almoço ou jantar?"."""
    if len(words) < 3 or not all(words) or words[0][-1:] != "," and words[1] not in _LIST_COORD:
        return False
    items = _list_items(words, 0)
    return max(items) == len(words) - 1 and not any(_finite_1sg(words, j) for j in items)
