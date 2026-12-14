"""Context score of the NOUN reading of a homograph."""

from bifonia.data import DET, NUMERIC, POS_AMBIGUOUS, PRON, QUANT
from bifonia.text import fold as _fold, strip_punct as _strip
from bifonia.vocab import voc
from bifonia.initial_noun import initial_noun_head
from bifonia.context import (
    _ADVERBIAL_DE, _ADV_BRIDGE, _ARTICLES, _COMPLEMENT_PREPS, _COORDINATION, _COPULA,
    _DEFERRAL_ADV, _DET_QUANT, _DE_CONTRACTIONS, _EVALUATIVE_ADJ, _INTENSIFIERS, _NEG_ADV,
    _POR_CONTRACTIONS, _POST_VERB_ADVERBS, _PRENOMINAL_ADJ, _TRANS_VERB, _is_infinitive, _left,
    _next, _next2, _prev, _prev2, _right, _FUNC_WORDS,
)


_SOBRE_INTENS = voc("sobre_intensifiers")
_TIME_ADVERBS = voc("time_adverbs")


def _finite_after(words: list, j: int) -> bool:
    """A finite verb at *j*, or after one time adverb there: the clause goes on
    past a time adverbial. Only endings that an adjective does not take count
    ("valerá", "aparece", "caiu"), so "uma noite clara" stays the object.
    "-eu" counts only after c/l/v/x: "europeu", "ateu", "judeu" are adjectives."""
    if j < len(words) and _strip(words[j]) in _TIME_ADVERBS and words[j][-1:] not in ".!?;:,":
        j += 1
    if j >= len(words):
        return False
    word = _strip(words[j])
    return word not in _FUNC_WORDS and word.endswith(("rá", "rão", "ece", "ou", "iu", "ceu", "leu", "veu", "xeu"))


_FEM_DET      = voc("fem_det")
_COURT_TERMS  = voc("court_terms")
_HEAD_VERBS   = voc("head_verbs")
_WOOD_CONTEXT = voc("wood_context")
_TER          = voc("possession_verbs")
_SPOON_KINDS  = voc("colher_spoon_kinds")
_BAKEWARE     = voc("bakeware")
_MOULD_CUES   = voc("mould_cues")
_HEAD_STATE   = voc("head_state")
_FORMA_SHAPE_PREV = voc("forma_shape_prev")
_FORMA_SHAPE_NEXT = voc("forma_shape_next")
_FORMA_LIGHT_VERBS = voc("forma_light_verbs")
_MOULD_FORMA_HEADS = {"pão", "pães"}
_FORMA_MANNER_COMPLEMENTS = {"alguma", "nenhuma", "geral", "que", "tal"}
_CLAUSE_MOULD_CUES = {"asse", "unte"}
_ADJ_OBJECT_DET = {"os", "as", "um", "uma", "uns", "umas", "este", "esta", "esse",
                   "essa", "aquele", "aquela"}
_SING_ARTICLES = voc("sing_articles")
_CONTRACTED_A = voc("contracted_a")
_TOLA_POSS_PREV = voc("tola_poss_prev")
_PERSON_POSS  = voc("person_possessive")
_MATERIAL_PREP = voc("material_prep")
_HEAD_LOCATIVE = voc("head_locative")
_TOLA_DET_PREV = voc("tola_det_prev")
_MOLHO_NOUN_PREV = voc("molho_noun_prev")
_DE_GOVERNING_VERBS = voc("de_governing_verbs")
_DE_STATE_NOUNS = voc("de_state_nouns")
_DE_STATE_HEADS = voc("de_state_heads")
_ABSTRACT_SUFFIXES = ("ção", "são", "dade", "eza", "ura", "ice", "ência", "ância", "ismo")
_OBJECT_PRONOUNS = voc("object_pronouns")
_OBJECT_DET = voc("object_determiners")
_A_LOCUTIONS = voc("a_locutions")
_FREQUENCY_NOUNS = voc("frequency_nouns")
_TIME_NOUNS = voc("time_nouns")
_DEGREE_NOUNS = voc("degree_nouns")
_EVALUATIVE_NOUNS = voc("evaluative_nouns")
_DURATION_MODIFIERS = voc("duration_modifiers")
_BAKE_PURPOSE = voc("bake_purpose")
_AROUND_PREP = voc("around_prep")            # "em torno" locution
# Adverbs that may stand between a clause-initial "molho" and its object.
_MOLHO_BRIDGE = (_ADV_BRIDGE | _NEG_ADV | _POST_VERB_ADVERBS | _DEFERRAL_ADV
                | _INTENSIFIERS | {"mais"})
_DET_QUANT_PRON_ADVERBIAL_DE = PRON | DET | QUANT | _ADVERBIAL_DE
_DET_QUANT_PRENOMINAL = DET | QUANT | _PRENOMINAL_ADJ
_ARTICLES_UM = _ARTICLES | {"um", "uma"}
_DET_POR = DET | _POR_CONTRACTIONS
_ARTICLES_QUANT = _ARTICLES | QUANT
_TER_COPULA = _TER | _COPULA


def _molho_takes_object(words: list, idx: int) -> bool:
    """Return True when a clause-initial "molho" is followed by its object.

    The verb molhar is rare next to the sauce noun, so a clause-initial "molho"
    is the noun unless a direct object marks the verb: an enclitic ("Molho-as"),
    an object pronoun ("Molho tudo") or an object determiner ("Molho as
    plantas"). Adverbs and fixed locutions may stand between them ("Molho
    sempre as plantas", "Molho de manhã as plantas", "Molho duas vezes os vasos").
    A degree or duration locution ("um pouco", "todo o dia") is skipped too. An
    evaluative noun after "um"/"uma" ("Molho uma delícia!") and a hyphenated
    compound ("Molho todo-o-terreno") are not objects.
    """
    if _next(words, idx).startswith("-"):
        return True
    j = idx + 1
    while j < len(words):
        tok = _strip(words[j])
        after = _strip(words[j + 1]) if j + 1 < len(words) else ""
        after2 = _strip(words[j + 2]) if j + 2 < len(words) else ""
        if tok in ("um", "uma") and (after in _EVALUATIVE_NOUNS or (
                after in _EVALUATIVE_ADJ and after2 in _EVALUATIVE_NOUNS)):
            return False                      # "uma delícia", "uma autêntica delícia"
        if tok in ("um", "uma") and after in _DEGREE_NOUNS and after2 == "de":
            return True                       # "um pouco de pão" is the object
        if after.startswith("-") and (tok in _OBJECT_PRONOUNS or tok in _OBJECT_DET):
            return False                      # "todo-o-terreno", "tudo-em-um"
        if tok in ("todo", "toda", "todos", "todas", "um", "uma") and (
                after in _TIME_NOUNS or (after in _ARTICLES and after2 in _TIME_NOUNS)):
            j += 1 if after in _TIME_NOUNS else 2    # "todo o dia", "uma noite"
            if j + 1 < len(words) and _strip(words[j + 1]) in _DURATION_MODIFIERS:
                j += 1                        # "uma noite inteira"
        elif ((tok == "de" and after in _ADVERBIAL_DE)
                or (tok in ("a", "à") and after in _A_LOCUTIONS)
                or ((tok in NUMERIC or tok in QUANT) and after in _FREQUENCY_NOUNS)
                or (tok in ("um", "uma") and after in _DEGREE_NOUNS)):
            j += 1                            # "de manhã", "duas vezes", "um pouco"
        elif tok in _OBJECT_PRONOUNS or tok in _OBJECT_DET:
            return True
        elif tok not in _MOLHO_BRIDGE:
            return False
        if words[j][-1:] in ".!?;:,":
            return False
        j += 1
    return False


def forma_is_shape_construction(words: list, idx: int) -> bool:
    """Return True for "forma" in a fixed shape construction, before any mould cue:
    a bare "forma" after a form of dar, ganhar, tomar or perder ("dá forma"), and
    "de forma" as manner ("de forma lenta"), except "pão de forma". A bare "forma"
    after a comma, or with a mould cue after it, is the object of the verb."""
    prev_word = _prev(words, idx)
    if prev_word in _FORMA_LIGHT_VERBS:
        # "Ganhei forma de silicone", "Toma, forma de bolo para ti": the mould as an object.
        after = _next2(words, idx) if _next(words, idx) == "de" else _next(words, idx)
        return after not in _MOULD_CUES and words[idx - 1][-1:] != ","
    return prev_word == "de" and not forma_is_mould_compound(words, idx)


def _clause(words: list, idx: int) -> list:
    """The tokens of the clause of *idx*: a token that ends in . ; ! or ? closes a clause."""
    start, end = idx, idx
    while start > 0 and words[start - 1][-1:] not in ".;!?":
        start -= 1
    while end < len(words) - 1 and words[end][-1:] not in ".;!?":
        end += 1
    return words[start:end + 1]


def forma_is_mould_compound(words: list, idx: int) -> bool:
    """Return True for "forma" in "pão de forma": the loaf takes its name from the
    mould. "de forma alguma" stays the manner."""
    return (_prev(words, idx) == "de" and _prev2(words, idx) in _MOULD_FORMA_HEADS
            and _next(words, idx) not in _FORMA_MANNER_COMPLEMENTS)


def score_noun(words: list, idx: int, tail: str = "") -> int:
    prev_word = _prev(words, idx)
    next_word = _next(words, idx)

    word = words[idx]
    # The noun "pelo" (hair) is masculine singular, so a feminine or plural word
    # before it ("ambos pelo", "guerra fria pelo") is no determiner or adjective
    # of it. A bare "a" is also the preposition of "montar a pelo" (bareback).
    if word == "pelo" and prev_word in _DET_QUANT_PRENOMINAL and prev_word != "cada" \
            and (prev_word in _FEM_DET or prev_word.endswith(("a", "s"))) \
            and (prev_word != "a" or next_word == "menos"):
        return 0
    score = 3 if initial_noun_head(words, idx) else 0
    # An intensifier before "sobre" is an adverb ("sabe muito sobre X"), and
    # "a/uma tola" fits the noun and the substantive adjective equally.
    if prev_word in _DET_QUANT and not (word == "sobre" and prev_word in _SOBRE_INTENS) \
            and word != "tola":
        score += 5
        # After a determiner "sobre" can only be the noun (the sail).
        if word == "sobre":
            score += 7
    # The concessive "posto que" and the absolute "posto isto/isso" open a
    # clause, closed o (Priberam «posto |pô|»: "posto isto, vamos ao trabalho").
    # Elsewhere "posto isto" is the 1sg of postar ("eu posto isto no blog").
    if word == "posto" and next_word in ("que", "isto", "isso") \
            and (idx == 0 or words[idx - 1][-1] == ","):
        score += 8
    # "do/da/dos/das" open a genitive.
    if next_word in _DE_CONTRACTIONS:
        score += 3
    # "de" + a concrete noun is a noun complement ("espeto de pau", "sopro de
    # vento"). "de" + a feeling or a state is the cause after a 1sg verb ("choro
    # de emoção", "tremo de frio"), except after a fixed noun head ("sopro de
    # alívio"). Not after a verb that takes "de" ("gosto de
    # café"), and not for a word whose noun POS maps to two readings (corte):
    # there the boost picks a sense, not a part of speech.
    next2 = _next2(words, idx)
    if (next_word == "de" and word not in _DE_GOVERNING_VERBS
            and word not in POS_AMBIGUOUS
            and next2 and not _is_infinitive(next2)
            and next2 not in _DET_QUANT_PRON_ADVERBIAL_DE
            and (word in _DE_STATE_HEADS
                 or (next2 not in _DE_STATE_NOUNS and not next2.endswith(_ABSTRACT_SUFFIXES)))):
        score += 4
    # Closed-o noun locutions «em torno de», «ao/no/do torno» and «em troco de»;
    # the 1sg verbs «torno»/«troco» never follow these prepositions.
    if word == "torno" and prev_word in _AROUND_PREP:
        score += 6
    if word == "troco" and prev_word == "em":
        score += 6
    # A clause-initial word followed by an adjective is a noun head ("erro
    # ortográfico", "peso ligeiro"): a 1sg verb takes an adverb or an object.
    # The -ico/-ica adjectives are proparoxytone and carry an accent ("ortográfico"),
    # while the verbs fico/explico/indica do not.
    # A determiner after the adjective makes the word a factitive verb ("Torno
    # prático este plano", "Torno prático o plano"). "a"/"o" count only when
    # the adjective and a clause-final object agree ("Torno pública a notícia").
    next3 = _strip(words[idx + 3]) if idx + 3 < len(words) else ""
    a_o_object = (next2 in ("a", "o") and next_word.endswith(next2)
        and next3.endswith(next2) and next3 not in _A_LOCUTIONS
        and not _is_infinitive(next3)
        and (idx + 3 == len(words) - 1 or words[idx + 3][-1:] in ".!?;:"))
    # "um/uma" + time noun with more of the clause after it is an adverbial
    # ("selo histórico um dia valerá muito"). A time phrase that ends the
    # clause, takes "de"/"que", or comes before an object determiner is the
    # factitive object ("torno mágica esta noite", "torno pública uma semana
    # de trabalho", "torno prático um dia o plano").
    after_time = idx + 4
    if after_time < len(words) and _strip(words[after_time]) in _DURATION_MODIFIERS:
        after_time += 1
    time_adverbial = (next2 in ("um", "uma") and next3 in _TIME_NOUNS
                      and words[after_time - 1][-1:] not in ".!?;:,"
                      and _finite_after(words, after_time))
    if idx == 0 and (next_word in ("ligeiro", "ligeira")
                     or next_word.endswith(("ico", "ica")) and next_word != _fold(next_word)) \
            and (next2 not in _ADJ_OBJECT_DET or time_adverbial) and not a_o_object:
        score += 4
    # A prenominal adjective before it makes it the noun head ("o atual governo").
    if prev_word in _PRENOMINAL_ADJ:
        score += 5
    # A complement preposition before it ("de gelo", "sem retorno"); not for
    # «colher», where "de colher" can be the infinitive.
    if prev_word in _COMPLEMENT_PREPS and word != "colher":
        score += 3
    # The spoon: "colher de chá", "com colher", "meia colher", "em forma de colher".
    if word == "colher" and (next_word == "de" and next2 in _SPOON_KINDS
                             or prev_word in ("com", "meia")
                             or prev_word == "de" and _prev2(words, idx) in ("forma", "formato")):
        score += 8
    # Coordination or comparison before it ("X e Y", "como X"): real text is
    # noun-dominant, so this cuts the most common false-verb error.
    if prev_word in _COORDINATION:
        score += 3
    # The object of a transitive verb ("encontrou consolo", "procura emprego").
    if prev_word in _TRANS_VERB:
        score += 3
    # The subject of an existential "há" that closes its clause: "Quando acordo
    # não há, há guerra." ("Quando acordo não há café." keeps the verb.)
    exist = idx + 2 if next_word == "não" else idx + 1
    if not tail and exist < len(words) and words[exist][:-1] == "há" and words[exist][-1] in ".,;:!?":
        score += 6
    # "pelo" as fur: "tem pelo", "o pelo", "pelo do cão". por+o never takes an
    # article of its own.
    if word == "pelo" and prev_word in _TER:
        score += 6
    if word == "pelo" and prev_word in _ARTICLES:
        score += 6
    if word == "pelo" and next_word in ("do", "da"):
        score += 5
    # "cão de pelo comprido". This +6 still loses to the fixed phrases of
    # score_adp ("de pelo menos" scores ADP 11 or more).
    if word == "pelo" and prev_word == "de":
        score += 6
    # The royal court (closed o) is feminine: «a corte», «na corte». The cut (open
    # ɔ, scored as VERB) is masculine.
    if word == "corte" and prev_word in _FEM_DET:
        score += 7
    # Court terms after it. Generic "de/do/da" stay out: "o corte do bolo".
    if word == "corte" and next_word in _COURT_TERMS:
        score += 3

    if word == "tola":
        # The colloquial head (skull) or the tola hardwood.
        left3 = _left(words, idx, 3)
        # A head-action verb before it ("bati com a tola"). A verb after it makes
        # tola the subject, the substantive adjective ("a tola perdeu X").
        if any(v in _HEAD_VERBS for v in left3):
            score += 6
        # A body-state verb after it ("a tola dele latejava").
        if any(v in _HEAD_STATE for v in _right(words, idx, 2)):
            score += 6
        # "a tola dele/dela"
        if prev_word in _TOLA_POSS_PREV and next_word in _PERSON_POSS:
            score += 5
        # "em tola", "de tola": the material
        if prev_word in _MATERIAL_PREP:
            score += 4
        # "na tola", "pela tola": the body part
        if prev_word in _HEAD_LOCATIVE:
            score += 5
        # "com a tola"
        if _prev2(words, idx) == "com" and prev_word in _SING_ARTICLES:
            score += 5
        # "[a] tola à roda", "tola ao ar"
        if next_word in _CONTRACTED_A and prev_word in _TOLA_DET_PREV:
            score += 4
        # "madeira de tola", "ripas de tola"
        if any(w in _WOOD_CONTEXT for w in left3 + _right(words, idx, 3)):
            score += 6

    # The noun IPA of "forma" (closed o) is the baking mould «fôrma» only. Every
    # other sense (shape, manner, 3sg formar) shares the open-o VERB reading, so
    # the noun keeps its score only with a mould cue.
    if word == "forma":
        # The imperatives count in their own clause only: "Asse o bolo; a forma dele
        # ficou perfeita" is the shape. Every other cue reads the whole text.
        clause = {_strip(w) for w in _clause(words, idx)}
        toks = [t for t in map(_strip, words) if t not in _CLAUSE_MOULD_CUES or t in clause]
        # Shape and manner idioms win over a stray cooking word ("a forma de
        # preparar a massa").
        # "tem (a) forma de", "é uma forma de": the shape or kind of a thing.
        lead = _prev2(words, idx) if prev_word in _ARTICLES_UM else prev_word
        shape = (prev_word in _FORMA_SHAPE_PREV
                 or lead in _TER_COPULA
                 or next_word == "como"
                 or (next_word == "de" and _is_infinitive(next2))
                 or next2 in _FORMA_SHAPE_NEXT)
        # "uma forma para fazer/o <bakeware>"
        purpose = (next_word == "para"
                   and (next2 in _BAKE_PURPOSE or next2 in _BAKEWARE
                        or (next2 in _SING_ARTICLES
                            and _strip(words[idx + 3] if idx + 3 < len(words) else "") in _BAKEWARE)))
        if shape:
            score = 0
        elif (any(t in _MOULD_CUES for t in toks)
              or (next_word == "de" and next2 in _BAKEWARE) or purpose):
            score += 6
        else:
            score = 0

    # The verb molhar takes a direct object or a clitic ("molho os pés",
    # "molho-as"), often after an adverb. These mark the noun instead:
    #   - an interrogative or a verb of lack before it ("que molho escolhes",
    #     "falta molho"). Interrogative "qual"/"quais" is decisive even before an
    #     article ("Qual molho, o branco?"); after an article or a contraction it
    #     is the relative pronoun, which a verb follows ("com a qual molho as plantas");
    #   - at the start of a clause, the absence of an object (_molho_takes_object);
    #   - elsewhere, "de" + a noun after it ("molho de tomate"), but not an
    #     adverbial locution ("molho de manhã as plantas").
    if word == "molho":
        no_object = next_word not in _ARTICLES_QUANT and not next_word.startswith("-")
        relative = _prev2(words, idx) in _DET_POR
        if prev_word in ("qual", "quais") and not relative:
            score += 12
        elif prev_word in _MOLHO_NOUN_PREV and no_object:
            score += 8
        if idx == 0 or words[idx - 1][-1:] in ",;:":
            if not _molho_takes_object(words, idx):
                score += 8
        elif next_word == "de" and next2 not in _ADVERBIAL_DE:
            score += 4
    return score
