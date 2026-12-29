"""
Context-based POS guessing for Portuguese heterophonic homographs.

Each scorer returns an integer; higher = more confident.
Negative scores signal anti-evidence for that POS.

score_noun and score_verb live in bifonia.noun_rules and bifonia.verb_rules,
the sense resolvers in bifonia.senses.
"""

from bifonia.data import (
    ADJ_IPA, ADP_IPA, AFTER_PREP, BASE_SCORE, BEFORE_PREP, DEFAULT_POS, DET, HOMOGRAPHS,
    NEVER_AFTER_PREP, NOUNS_IPA, POS_SENSES, PRON, QUANT, SOBRE_GOV, VERBS_IPA,
)
from bifonia.text import (
    DEVERBAL_SUFFIXES as _DEVERBAL_SFX, looks_verb as _looks_verb, strip_punct as _strip,
)
from bifonia.vocab import voc
from bifonia.context import (
    _finite_1sg, _is_verb_form,
    _ARTICLES, _COPULA, _DEFERRAL_ADV, _DET_QUANT, _ENCLITICS, _FUNC_WORDS, _INTENSIFIERS,
    _NEG_ADV, _PASSIVE_AUX, _SPEAKER_MARKERS, _TEMPORAL_CONJ, _has_participle_ending,
    _is_infinitive, _is_numeric, _is_participle, _left, _list_item, _next, _next2, _prev, _prev2,
    _right,
)
from bifonia.noun_rules import forma_is_mould_compound, forma_is_shape_construction, score_noun
from bifonia.verb_cue import adverb_cue
from bifonia.verb_rules import _after_opening_time_adverb, score_verb


_AFTER_PREP_WEAK = voc("after_prep_weak")   # time adv/pron: weak ADP credit
_PARA_INITIAL_VERB_NEXT = voc("para_initial_verb_next")
# per-word semantic lists
_PELO_FIXED   = voc("pelo_fixed")
_PELO_ROUTE   = voc("pelo_route")
_PELO_STRANDING_VERBS = voc("pelo_stranding_verbs")
_COMPARATIVES = voc("comparatives")
_PURE_NEG     = voc("pure_negation")
_SOBRE_ADP_QUANT = voc("sobre_adp_quant")
_CLITICS_ALL  = voc("clitics_all")
_EXCL_DET     = voc("exclamative_det")
_PERFECT_AUX = {"ter", "tê", "tem", "têm", "tinha", "tinham", "tenha", "tenham", "tivesse",
                "tivessem", "teria", "teriam", "tido", "tendo", "havia", "haviam", "haja", "hajam",
                "houvesse", "houvessem", "haver", "havendo"}
_OBJECT_START = {"o", "a", "os", "as", "um", "uma", "me", "te", "lhe", "nos", "vos", "lhes"}
_DET_QUANT_EXCL = DET | QUANT | _EXCL_DET
_DET_QUANT_PRON = DET | QUANT | PRON
_PRON_NEG_TEMPORAL = PRON | _NEG_ADV | _TEMPORAL_CONJ
_COPULA_AUX = _COPULA | _PASSIVE_AUX | _PERFECT_AUX
_DET_PRON = DET | PRON | {"ambos", "ambas"}


def score_adp(words: list, idx: int, tail: str = "") -> int:
    word = words[idx]
    prev_word = _prev(words, idx)
    next_word = _next(words, idx)

    if next_word in NEVER_AFTER_PREP:
        return 0

    score = 0
    if prev_word in BEFORE_PREP:
        score += 5
    if next_word in AFTER_PREP:
        score += 2 if next_word in _AFTER_PREP_WEAK else 5
    if _is_numeric(next_word):
        score += 5
    if _is_infinitive(next_word):
        score += 2

    if word == "para":
        # A clause-initial "para" is the preposition ("Para mais informações", "Para já")
        # unless a verb cue follows or the AFTER_PREP credit already decides.
        if (idx == 0 or words[idx - 1][-1] in _PUNCT_MARKS) and next_word and not tail \
                and next_word not in _PARA_INITIAL_VERB_NEXT \
                and (next_word not in AFTER_PREP or next_word in _AFTER_PREP_WEAK):
            score += 4
        # "para não/nunca X" is purpose + a negated infinitive. Frequency adverbs
        # stay out: "pára sempre" is the verb.
        if next_word in _PURE_NEG:
            score += 4
        # Purpose + a nominalised verb phrase: "para análise", "para revisão".
        if next_word.endswith(_DEVERBAL_SFX):
            score += 4
        # "para depois/amanhã": the weak +2 alone loses to the verb's DET-2-back +3.
        # Kept narrow, because "sempre/logo/aqui/lá" also follow the verb "pára".
        if next_word in _DEFERRAL_ADV:
            score += 3
        # A first "para todos/todas" is purpose; "pára tudo" stays the verb.
        if idx == 0 and next_word in ("todos", "todas"):
            score += 3
        # "está pronto para": a copula and a predicative adjective before it.
        if _prev2(words, idx) in _COPULA:
            score += 4

    if word == "pelo":
        # Fixed phrases ("pelo menos", "pelo seu bem", "pelo Natal").
        if next_word in _PELO_FIXED:
            score += 6
        # Route and place nouns that AFTER_PREP lacks.
        if next_word in _PELO_ROUTE:
            score += 5
        # Passive agent: a participle in the 3 tokens before ("foi aprovado pelo X").
        if any(_has_participle_ending(w) for w in _left(words, idx, 3)):
            score += 5
        # The correlative "tanto pelo X como/quanto pelo Y".
        if prev_word == "tanto" and any(w in ("como", "quanto") for w in _right(words, idx, 8)):
            score += 4
        # por+o already holds the article, so an article after it rules out the
        # contraction.
        if next_word in _ARTICLES:
            score -= 8
        elif idx > 0:
            # por+o + a noun is the dominant reading ("pelo caminho"); a fur cue in
            # score_noun can still outscore it. A sentence-initial "Pelo" is the
            # 1sg verb.
            score += 3

    if word == "sobre":
        # A governing noun or verb before it ("falou sobre X").
        if prev_word in SOBRE_GOV:
            score += 6
        # A quantifier before it: "sabe muito sobre", "aprendeu pouco sobre".
        if prev_word in _SOBRE_ADP_QUANT:
            score += 5
        # "sobre o/este/ela": reinforces AFTER_PREP to beat the verb's DET-2-back cue.
        if next_word in _DET_PRON:
            score += 3
        # Mid-sentence "sobre" is almost always the preposition, except after a
        # pronoun, a negation or frequency adverb, or a temporal conjunction.
        if idx > 0 and prev_word not in _PRON_NEG_TEMPORAL:
            score += 2

    return score



_SOLTA_OBJECT_DET = {"um", "uma", "uns", "umas", "o", "os", "as", "a"}
_SOLTA_SUBORDINATORS = voc("clause_subordinators")
_SOLTA_PROCLITICS = {"se", "me", "te", "lhe", "nos", "vos"}
_PUNCT_MARKS = ".,;:!?"
_NOT_OBJECT = voc("prep_governing") | voc("ambiguous_preps") | voc("time_adverbs") | voc("adv_bridge") | voc("conj_subjunctive") | {"antes", "sem", "entre", "durante", "perante", "sobre", "após", "contra"}


def _solta_is_verb(words: list, idx: int, tail: str):
    """Return True when "solta" or "soltas" is the verb, False when it is the adjective for sure (a
    comma sets it apart: "A menina, solta e feliz, corria"; "soltas" with no "tu"), and None when
    the adjective rules decide.

    The verb has a proclitic before it ("que se solta"), an object, an article or an enclitic after
    it ("o gato solta pêlo", "solta a fibra", "solta-se"), or a subject noun after a subordinator
    ("quando o cavalete solta")."""
    prev_word, next_word = _prev(words, idx), _next(words, idx)
    prev_raw = words[idx - 1] if idx else ""
    if prev_word in _SOLTA_PROCLITICS:
        return True
    plural = _strip(words[idx]) == "soltas"
    if plural and prev_word != "tu" and not next_word.startswith("-"):
        return False
    if not tail and (
            next_word.startswith("-") or next_word in _SOLTA_OBJECT_DET
            or next_word == "pelo" and words[idx + 1][-1] in _PUNCT_MARKS
            or _object_like(next_word)):
        return True
    if prev_raw[-1:] == "," and (tail == "," or next_word == "e" and _adjective_like(_next2(words, idx))):
        return False
    if prev_word in _COPULA or prev_raw[-1:] in tuple(_PUNCT_MARKS):
        return None
    left = []
    for k in range(1, 5):
        if idx - k < 0 or (k > 1 and words[idx - k][-1] in _PUNCT_MARKS):
            break
        left.append(_strip(words[idx - k]))
    return True if any(w in _SOLTA_SUBORDINATORS for w in left) else None


def _object_like(word: str) -> bool:
    """Return True for a content word that can open an object: no function word, preposition,
    determiner, time adverb or verb form."""
    return (word.isalpha() and word not in _FUNC_WORDS and word not in _DET_QUANT
            and word not in _NOT_OBJECT and not _is_verb_form(word) and not word.endswith(("am", "em")))


def _adjective_like(word: str) -> bool:
    return word.endswith(("z", "o", "l")) and word not in ("faz", "traz", "diz")


def score_adj(words: list, idx: int, tail: str = "") -> int:
    prev_word = _prev(words, idx)
    prev2_word = _prev2(words, idx)
    next_word = _next(words, idx)
    prev_raw = words[idx - 1] if idx > 0 else ""

    score = 0

    # Predicative: a copula before it.
    if prev_word in _COPULA:
        score += 5
    # "solto" and "posto" after a copula or an auxiliary ("foi solto", "tinha
    # posto"), or coordinated with a participle ("foi preso e solto"), are the
    # participle or adjective, closed o (Priberam «solto |ô|», «posto |pô|»).
    # The 1sg ("eu solto o cão", "fico calado e solto um suspiro") is open: an
    # enclitic after it, or an object after "PART e", marks the verb.
    if words[idx] in ("solto", "posto") and not next_word.startswith("-"):
        if prev_word in _COPULA_AUX \
                or prev_word.startswith("-") and prev2_word in _PERFECT_AUX:
            score += 10
        elif prev_word == "e" and _is_participle(prev2_word) and next_word not in _OBJECT_START:
            score += 8
    # The participle "posto" takes only these cues; the generic adjective
    # cues below would read "amanhã posto isto" (1sg of postar) as one.
    if words[idx] == "posto":
        return score

    # Comparative or superlative: "mais/menos seco".
    if prev_word in _COMPARATIVES:
        score += 4

    # Degree: "muito seco", "particularmente seco".
    if prev_word in _INTENSIFIERS:
        score += 2
    if prev_word.endswith("mente"):
        score += 4
    # "foi particularmente seco"
    if prev2_word in _COPULA and prev_word.endswith("mente"):
        score += 3

    if _strip(words[idx]) in ("solta", "soltas"):
        verb = _solta_is_verb(words, idx, tail)
        if verb:
            return score
        if verb is False:
            return score + 8

    # Attributive "DET NOUN ADJ", "Que ideia tola", "nenhum produto seco", in one
    # clause ("Depois do banho, seco" is two).
    across_boundary = prev_word == "" or (prev_raw and prev_raw[-1] in ".,;:!?")
    if prev2_word in _DET_QUANT_EXCL \
            and prev_word not in _DET_QUANT_EXCL \
            and not across_boundary:
        score += 4

    # A bare determiner before it (a noun phrase head; less common for ADJ).
    if prev_word in _DET_QUANT_PRON:
        score += 3

    # Postpositive "NOUN ADJ": a content word right before it, in the same clause.
    # It has more than 2 characters, which skips every one- and two-character word, such
    # as the prepositions "a", "de" and "em". It is not a function word and does
    # not look like a finite verb, and no determiner follows ("seco os pratos" is
    # a verb + object). An enclitic ("disse-me") marks a verb host, not a noun.
    prev_looks_verb = (_looks_verb(prev_word)
                       or ("-" in prev_word and prev_word.rsplit("-", 1)[-1] in _CLITICS_ALL))
    if (prev_word and len(prev_word) > 2
            and prev_raw[-1] not in ".,;:!?"
            and prev_word not in _FUNC_WORDS
            and next_word not in _DET_QUANT
            and not prev_looks_verb):
        score += 3

    return score


# Words whose DEFAULT_POS is NOUN and whose other reading is a finite verb form
# ("o gosto" against "gosto de"). In expository text the noun is the dominant
# reading, so guess_pos adds NOUN_PRIOR to the noun. The prior beats a bare 1sg
# form (+2), ties a determiner two places back (+3), and a tie goes to
# DEFAULT_POS; a strong cue (+4 or more) or two cues still win. An infinitive
# ("colher") is a cue of its own, and a noun whose senses have two IPAs
# ("corte": court and cut) has no single reading to favour.
NOUN_PRIOR = 2
# Noun (or adjective) words whose homographic verb form follows a pre-verbal adverb with a
# complement: "Sempre bolo", "Às vezes choro sem motivo". The participles posto and solto
# and the same-POS words stay out.
_ADVERB_VERB_WORDS = frozenset(
    w for w, pos in DEFAULT_POS.items()
    if pos in ("NOUN", "ADJ") and w in VERBS_IPA and w in NOUNS_IPA | ADJ_IPA
    and w not in {"posto", "solto", "sede", "corte", "tola", "colher"}) | {"pelo"}
_PRIOR_WORDS = frozenset(
    w for w, pos in DEFAULT_POS.items()
    if pos == "NOUN" and not _is_infinitive(w)
    and len({HOMOGRAPHS[w][s] for s in POS_SENSES[w]["NOUN"]}) == 1)


def _noun_prior_applies(words: list, idx: int) -> bool:
    """Return True unless the 1sg verb reading is likely: at a clause start,
    after "só" ("só sossego") or a temporal conjunction ("quando acordo"), or
    in a sentence with a first- or second-person word (speech, where "gosto de"
    and "olho para" are frequent)."""
    prev_raw = words[idx - 1] if idx > 0 else ""
    if not prev_raw or prev_raw[-1] in ".,;:!?" and not _list_item(words, idx) \
            or prev_raw == "só" or prev_raw in _TEMPORAL_CONJ \
            or _after_opening_time_adverb(words, idx):
        return False
    # A copula never takes a 1sg verb after it ("você é desprezo"), even in speech.
    if prev_raw in _COPULA:
        return True
    return not any(_strip(w) in _SPEAKER_MARKERS for i, w in enumerate(words) if i != idx)


# "Tem jogo com X, jogo para Y": the verb opens a list of nouns
_EXISTENTIAL = {"tem", "têm", "há", "existe", "existem", "havia", "tinha", "tinham"}
_LIST_ITEM_PREPS = {"para", "de", "do", "da", "dos", "das", "com", "em", "no", "na", "nos", "nas", "sem", "por"}
# a word that opens a clause, so what follows is no item of the list ("Tem dias que acordo, jogo com eles")
_CLAUSE_OPENERS = {"que", "quem", "quando", "onde", "se", "eu", "porque", "como"}


def _repeated_list_noun(words: list, idx: int) -> bool:
    """Return True for an item of a list that repeats one noun at least three times: the word
    stands right after "tem" or "há" and before a preposition, each later occurrence follows a
    comma or "e" and stands before a preposition, and no clause opens in the list or goes on
    after "e" ("Tem jogo com X, jogo para Y e jogo para Z")."""
    word = words[idx]
    stripped = [_strip(w) for w in words]
    places = [k for k, w in enumerate(stripped) if w == word]
    if len(places) < 3 or idx == places[0] or places[0] == 0 or stripped[places[0] - 1] not in _EXISTENTIAL:
        return False
    if any(_next(words, k) not in _LIST_ITEM_PREPS for k in places) \
            or any(words[k - 1][-1] != "," and words[k - 1] != "e" for k in places[1:]):
        return False
    span = range(places[0], places[-1])
    if _CLAUSE_OPENERS & {stripped[k] for k in span} or any(words[k][-1] in ".!?:;" for k in span):
        return False
    return not any(stripped[j - 1] == "e" and stripped[j] != word
                   and (_is_verb_form(stripped[j]) or _finite_1sg(words, j)) for j in range(places[0] + 2, len(words)))


def guess_pos(words: list, idx: int, proper: bool = False, tail: str = "") -> str:
    """Return the most likely UDEP POS tag for the ambiguous word at *idx*.

    *proper* marks a mid-sentence capitalised word (a likely proper noun, as in
    "Cerro Corá"): it adds a strong NOUN bias unless an enclitic after it marks
    a verb host. When no POS scores above 0, or several tie, the word's
    DEFAULT_POS wins. *tail* is the punctuation that the caller stripped off
    the target.
    """
    return pos_with_evidence(words, idx, proper, tail)[0]


def pos_with_evidence(words: list, idx: int, proper: bool = False, tail: str = "",
                      priors: bool = True) -> tuple:
    """Return (POS, evidence) of :func:`guess_pos`. The evidence is False when the POS is the
    DEFAULT_POS of a word with no positive score or with a tie, and True when a rule decided.
    With *priors* False, the evidence is also False unless the rules alone, without the
    frequency priors (BASE_SCORE, NOUN_PRIOR), give this POS the only highest positive score."""
    word = words[idx]
    # A word alone is a citation form: no context, so its default reading.
    if len(words) == 1:
        return DEFAULT_POS.get(word, "NOUN"), False
    if word == "forma" and forma_is_shape_construction(words, idx):
        return "VERB", True
    if word == "forma" and forma_is_mould_compound(words, idx):
        return "NOUN", True
    # A clause-initial preposition never takes a comma ("Para, todos!"); inside a
    # clause a parenthesis can follow it ("dias para, então, ser usado").
    no_adp = tail == "," and (idx == 0 or words[idx - 1][-1:] in ".!?:")
    # "pelo" is por + o and takes a noun phrase: at the clause end it is the noun or the verb,
    # unless the noun phrase was left out ("Votou pelo sim, e não pelo.").
    if word == "pelo" and (idx + 1 == len(words) or tail[:1] in (".", "!", "?", ";", ":")) \
            and _prev(words, idx) != "não" and _prev(words, idx) not in _PELO_STRANDING_VERBS:
        no_adp = True
    # A first word before a name is the preposition: "Pelo Pedro", "Para Maria",
    # and so is its repeat in a correlative pair: "Pelo Sim Pelo Não".
    if not no_adp and proper and word in ADP_IPA and (idx == 0 or _prev2(words, idx) == word):
        return "ADP", True
    if word in NOUNS_IPA and word in VERBS_IPA and _repeated_list_noun(words, idx):
        return "NOUN", True
    # Corpus-frequency priors, small enough that any context signal overrides them.
    bias = BASE_SCORE.get(word, {})

    scores = {}
    if not no_adp and word in ADP_IPA:
        scores["ADP"] = score_adp(words, idx, tail) + bias.get("ADP", 0)
    if word in NOUNS_IPA:
        scores["NOUN"] = score_noun(words, idx, tail) + bias.get("NOUN", 0)
    if word in VERBS_IPA:
        scores["VERB"] = score_verb(words, idx, tail) + bias.get("VERB", 0)
    if word in ADJ_IPA:
        scores["ADJ"] = score_adj(words, idx, tail) + bias.get("ADJ", 0)

    prior = dict(bias)
    if word in _PRIOR_WORDS and "VERB" in scores and _noun_prior_applies(words, idx):
        scores["NOUN"] += NOUN_PRIOR
        prior["NOUN"] = prior.get("NOUN", 0) + NOUN_PRIOR

    if proper and "NOUN" in scores:
        nxt = _next(words, idx)
        if not (nxt.startswith("-") and nxt[1:] in _ENCLITICS):
            scores["NOUN"] += 12

    # "pelo" is the verb only before an article ("Primeiro pelo o tomate"): "pelo fim" is por + o.
    if "VERB" in scores and not proper and (word in _ADVERB_VERB_WORDS and adverb_cue(words, idx, tail)
                             and (word != "pelo" or _next(words, idx) in _ARTICLES)):
        return "VERB", True

    best_score = max(scores.values())
    if best_score <= 0:
        default = DEFAULT_POS.get(word, "NOUN")
        return (default if default != "ADP" or not no_adp else max(scores, key=scores.get)), False

    winners = [pos for pos, s in scores.items() if s == best_score]
    if len(winners) == 1:
        if priors:
            return winners[0], True
        rules = {pos: s - prior.get(pos, 0) for pos, s in scores.items()}
        best = rules.pop(winners[0])
        return winners[0], best > 0 and all(best > s for s in rules.values())
    return DEFAULT_POS.get(word, winners[0]), False
