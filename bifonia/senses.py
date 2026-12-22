"""Narrow a guessed POS to one meaning slug."""

from bifonia.cues import SENSE_CUES
from bifonia.data import AUX_VERBS, DEFAULT_POS, DET, POS_SENSES, SENSE_POS
from bifonia.text import (
    cue_score as _cue_score, fold as _fold, folded as _folded, is_own as _is_own,
    rivals as _rivals, strip_punct as _strip,
)
from bifonia.vocab import voc
from bifonia.noun_rules import _BAKE_PURPOSE, _BAKEWARE, _TER_COPULA, forma_is_mould_compound
from bifonia.verb_rules import _sede_is_imperative
from bifonia.verb_cue import enclitic_after, first_person
from bifonia.context import (
    _ARTICLES, _COPULA, _PRENOMINAL_ADJ, _finite_1sg, _is_verb_form, _left, _next, _next2, _prev, _prev2, _right,
)


# meaning cues of the two noun senses of "sede"
_SEDE_SEAT   = voc("sede_seat_cues")
_SEDE_THIRST = voc("sede_thirst_cues")
_SEDE_MOTION = voc("sede_motion_verbs")
_MOTION_ADV = {"logo", "depois", "ontem", "hoje", "já", "todos", "todas"}
# "molho" bundle cues (open ɔ) vs the default sauce reading (closed o); soaking is closed
_BUNDLE_THINGS = voc("bundle_things")       # unambiguous bundles: "molho de chaves"
_BUNDLE_AMBIG  = voc("bundle_ambiguous")    # greens, bundle only with a gathering verb
_BUNDLE_VERBS  = voc("bundle_verbs")        # pick/buy/tie/hold → resolves the greens
_EAST_HEADS = voc("este_east_heads")        # "zona este", "lado este"
_SEDE_SPEAKER_STATE = voc("sede_speaker_state")
_SEDE_HAVE = voc("sede_have_verbs")
_SEDE_PLACE_PREPS = {"em", "no", "na", "nos", "nas"}
_SEDE_ABSTRACT = ("ção", "são", "mento", "dade", "ência", "ância", "ismo", "tude")


def _sede_scores(words: list, idx: int) -> tuple:
    """Return the (seat, thirst) scores of "sede".

    Both senses are nouns. The preposition frame is the strongest cue ("sede de
    X" → thirst, "sede da/do X" → seat), with the sede_*_cues.voc wordlists in
    the ±3 window.
    """
    prev_word = _prev(words, idx)
    next_word = _next(words, idx)
    next2 = _next2(words, idx)

    seat = thirst = 0
    if next_word in {"da", "do", "das", "dos"}:
        seat += 3
    # "sede mais antiga do país": a degree word, an adjective, then a possessor
    if next_word in {"mais", "menos", "muito"} and _right(words, idx, 3)[2:][:1] in (["da"], ["do"], ["das"], ["dos"]):
        seat += 3
    if next_word == "de":
        if next2 in DET:                       # "sede de uma organização/do clube" = HQ
            seat += 3
        elif next2 in _SEDE_SEAT:              # "sede de futebol clube" = HQ
            seat += 4
        elif next2 in _SEDE_THIRST or next2.endswith(_SEDE_ABSTRACT):  # "sede de poder/reconhecimento"
            thirst += 4
        else:                                  # "sede de Atenas/Lisboa" (place) → HQ
            seat += 2
    if prev_word == "de":                       # "morto de sede", "queixou-se de sede"
        thirst += 3
    # "Estou com sede na sede": a speaker's state, even before a place word.
    # "com sede em São Paulo" and "com sede nova" stay seats, unless a later "sede" is the seat.
    if prev_word == "com" and _prev2(words, idx) in _SEDE_SPEAKER_STATE \
            and next_word not in _SEDE_SEAT \
            and (next_word not in _SEDE_PLACE_PREPS or any(_strip(w) == "sede" for w in words[idx + 1:])):
        thirst += 6
    if prev_word == "em" and next_word == "de":  # the legal locution "em sede de recurso"
        seat += 6
    if prev_word == "como":                     # "tem como sede a cidade" = HQ
        seat += 3
    if prev_word in {"na", "à", "numa", "pela", "duma"}:   # locative: the HQ building
        seat += 2
    # "voltou para a sede"; "água para a sede" is thirst.
    left3, left4 = _left(words, idx, 3), _left(words, idx, 4)
    if prev_word in _ARTICLES and _prev2(words, idx) == "para" \
            and (left3[2:] and left3[2] in _SEDE_MOTION
                 or left4[3:] and left4[2] in _MOTION_ADV and left4[3] in _SEDE_MOTION):
        seat += 2
    if next_word in {"no", "na", "nos", "nas", "em"}:      # "sede no Porto" = HQ at a place
        seat += 3
    rivals = _rivals(words, idx)
    window = [_strip(words[i]) for i in range(max(0, idx - 3), min(len(words), idx + 4))
              if i != idx and _is_own(idx, i, rivals)]
    seat_cues = sum(w in _SEDE_SEAT for w in window)
    seat += seat_cues
    thirst += sum(w in _SEDE_THIRST for w in window)
    # "tenho sede de vencer", "sente sede": thirst, unless a seat noun or an owner stands near
    # ("a empresa tem sede de operações em Paris", "tem sede em Lisboa", "tem sede da empresa").
    if prev_word in _SEDE_HAVE and not seat_cues \
            and next_word not in _SEDE_PLACE_PREPS | {"da", "do", "das", "dos"} \
            and not (next_word == "de" and next2 in DET):
        thirst += 6

    return seat, thirst


def _resolve_sede(words: list, idx: int) -> str:
    """Return SEAT (HQ, open ɛ) or THIRST (closed e, also the tie) for "sede"."""
    seat, thirst = _sede_scores(words, idx)
    return "seat" if seat > thirst else "thirst"


_DE_FORMS = {"de", "do", "da", "dos", "das"}
_PUNCT_END = ".,;:!?"
_INFINITIVE_END = ("ar", "er", "ir", "or")
_CARDINALS = {"norte", "sul", "oeste", "leste"}
_EAST_PREPS = {"ao", "do", "no", "pelo", "num"}
_EAST_NEXT_PREPS = {"durante", "até", "em", "com", "para", "ao", "à", "sem"}


def _resolve_este(words: list, idx: int) -> str:
    """Return EAST (open ɛ) or THIS (the demonstrative, closed e, the default).

    East needs one frame: a region noun right before it with no comma between
    and no nominal after it ("a zona este da cidade"); "ao/do/no/pelo/num este"
    before "de", a conjunction or the clause end; or a coordinated cardinal point
    ("norte e este", "de este a oeste"). A verb, a conjunction or a nominal after a
    region noun ("na zona este é", "região este ano") leaves the demonstrative.
    """
    prev_word, next_word, next2 = _prev(words, idx), _next(words, idx), _next2(words, idx)
    here_ends = words[idx][-1] in _PUNCT_END
    clause_end = here_ends or idx + 1 == len(words)
    prev_open = idx > 0 and words[idx - 1][-1] not in _PUNCT_END
    closes = clause_end or next_word in _DE_FORMS | {"e", "ou"}
    if prev_open and prev_word in _EAST_HEADS and (clause_end or next_word in _DE_FORMS):
        return "east"
    if prev_open and prev_word in _EAST_PREPS and (closes or next_word in _EAST_NEXT_PREPS):
        return "east"
    # "de este a oeste", "este e oeste", "norte e este" (before a clause end or "de")
    if prev_word in {"e", "ou"} and _prev2(words, idx) in _CARDINALS and closes:
        return "east"
    if not here_ends and next2 in _CARDINALS and (next_word in {"e", "ou"}
                                                  or prev_word == "de" and next_word in {"a", "para"}):
        return "east"
    return "this"


# Verb forms that need a first-person cue: the noun is the dominant reading and stays
# unmarked, because a speaker word elsewhere in the sentence does not make a verb.
_OBJECT_START = voc("verb_object_start")
_CLITIC_BEFORE_VERB = {"o", "os", "nos", "vos", "lhe", "lhes", "se", "me", "te"}
_NOT_BEFORE_VERB = voc("determiners") | {"de", "em", "por", "para", "com", "sem", "até", "sobre",
                                          "entre", "a", "ao", "que"}


# Words whose verb needs a cue: the noun is the default.
NOUN_DEFAULT_WORDS = ("controlo", "reembolso", "concerto", "endereço", "segredo")
_SUBORDINATORS = voc("clause_subordinators")


def _subordinate_clause_before(words: list, idx: int) -> bool:
    """Return True when the comma clause before the word opens with a subordinator and holds
    a finite verb form after it."""
    start = idx - 1
    while start > 0 and words[start - 1][-1] not in ".,;:!?":
        start -= 1
    pair = " ".join(_strip(w) for w in words[start:start + 2])
    if pair in _SUBORDINATORS:
        first = start + 2
    elif _strip(words[start]) in _SUBORDINATORS:
        first = start + 1
    else:
        return False
    return any(_is_verb_form(_strip(words[j])) or _finite_1sg(words, j) for j in range(first, idx))


def _comma_clause_object(words: list, idx: int) -> bool:
    """Return True when a comma stands right before the word, no punctuation follows it and an
    object word follows it. A bare "a" is an object only after a subordinate clause: after
    "Bem," or "Sim," it is a preposition ("segredo a dois")."""
    next_word = _next(words, idx)
    if idx == 0 or words[idx - 1][-1] != "," or words[idx][-1] in _PUNCT_END:
        return False
    if next_word == "a":
        return _subordinate_clause_before(words, idx) and _next2(words, idx) != _strip(words[idx])
    return next_word in _OBJECT_START | _ARTICLES


def _after_neg(words: list, idx: int) -> bool:
    """Return True when "não" stands right before the word with no punctuation between."""
    return idx > 0 and words[idx - 1].lower() == "não"


def _resolve_noun_or_1sg(noun: str, verb: str, clause_initial: bool = False,
                         noun_next: frozenset = frozenset(), extra_start: frozenset = frozenset(),
                         after_neg: bool = False):
    """Return a resolver that gives *verb* on a first-person cue and *noun* otherwise. With
    *after_neg* set, "não" right before the word and, after a comma, an object after it are cues too ("o que não
    controlo", "Quando tempero os metais, controlo a temperatura")."""
    return lambda words, idx: verb if (first_person(words, idx, clause_initial, extra_start)
                                       or after_neg and (_after_neg(words, idx) or _comma_clause_object(words, idx))) \
        and _next(words, idx) not in noun_next else noun


def _subject_phrase(words: list, idx: int) -> bool:
    """Return True when a determiner opens the clause and no verb stands before *idx*:
    "O mar cerca a ilha", but not "A casa tem cerca a toda a volta"."""
    start = idx
    while start > 0 and words[start - 1][-1] not in ".!?:;":
        start -= 1
    return start < idx and _strip(words[start]) in _ARTICLES | {"um", "uma", "uns", "umas"} \
        and not any(_strip(w) in _TER_COPULA | AUX_VERBS for w in words[start:idx])


def _resolve_cerca(words: list, idx: int) -> str:
    """Return "enclose" (3sg verb, open ɛ) with a clitic before it, an enclitic
    after it, or a subject before it and an object after it. "cerca de" and "a
    cerca" stay "fence" (the noun and the adverb, closed e)."""
    prev_word, next_word = _prev(words, idx), _next(words, idx)
    if next_word in _DE_FORMS:
        return "fence"
    if enclitic_after(words, idx):
        return "enclose"
    # After a copula "o" is the article of a quoted word: "é o 'cerca'".
    if prev_word in _CLITIC_BEFORE_VERB and _prev2(words, idx) not in _COPULA:
        return "enclose"
    if not prev_word or prev_word in _NOT_BEFORE_VERB:
        return "fence"
    if next_word in {"a", "as"}:
        return "enclose" if _subject_phrase(words, idx) else "fence"
    return "enclose" if next_word in _OBJECT_START else "fence"


_SUBJUNCTIVE_TRIGGERS = {"que", "talvez", "oxalá", "embora", "caso", "se", "tomara"}
_OBJECT_CLITICS = {"me", "te", "lhe", "nos", "vos", "lhes", "se"}
_SUBJECT_PRONOUNS = {"isso", "isto", "aquilo", "tudo", "nada", "ele", "ela", "eles", "elas", "ninguém"}


def _resolve_interesse(words: list, idx: int) -> str:
    """Return "concern" (the subjunctive of interessar, open ɛ) after a trigger and a subject
    pronoun or a clitic: "que isso interesse", "que lhe interesse", "talvez te interesse", or
    with an enclitic. After an article ("se o seu interesse é") the word is the noun."""
    if enclitic_after(words, idx):
        return "concern"
    prev_word = words[idx - 1] if idx else ""
    before = words[idx - 2] if idx > 1 else ""
    if prev_word in _SUBJECT_PRONOUNS | _OBJECT_CLITICS and before in _SUBJUNCTIVE_TRIGGERS | _SUBJECT_PRONOUNS:
        return "concern"
    return "interest"


_LOGO_STRONG = voc("logo_noun_prev_strong")
_LOGO_WEAK = voc("logo_noun_prev_weak")
_LOGO_COPULAS = voc("logo_clause_copulas")
_LOGO_OPENERS = voc("logo_clause_openers")
_LOGO_FILLERS = voc("logo_group_fillers")
_LOGO_OWNERS = voc("logo_owner_nouns")
_LOGO_ADVERB_NEXT = voc("logo_adverb_next")
_LOGO_ADVERBIAL_PREPS = voc("logo_adverbial_preps")
_LOGO_ADVERBIAL_HEADS = voc("logo_adverbial_heads")
_LOGO_ARTICLES = {"o", "a"}
_LOGO_INSIDE_CLAUSE = {"um", "uma", "nosso", "nossa", "meu", "minha", "teu", "tua", "seu", "sua"}
_CLITIC_BEFORE_ARTICLE = {"quem", "não", "nunca"}


def _group_opens_clause(words: list, idx: int) -> bool:
    """Return True when the determiner group right before *idx* ("o outro", "o mais novo", "este")
    is the first thing in its clause."""
    j = idx - 1
    while j >= 0 and (_strip(words[j]) in _LOGO_WEAK | _LOGO_FILLERS):
        j -= 1
    if j >= 0 and _strip(words[j]) in _LOGO_ARTICLES and j < idx - 1:
        j -= 1
    return j < 0 or words[j][-1] in _PUNCT_END or _strip(words[j]) in _LOGO_OPENERS


def _logo_adverbial_after(words: list, idx: int) -> bool:
    """Return True when the words after *idx* continue the adverb: "logo depois", "logo a seguir",
    "logo de manhã"."""
    if words[idx] != _strip(words[idx]):
        return False
    next_word = _next(words, idx)
    return next_word in _LOGO_ADVERB_NEXT or (
        next_word in _LOGO_ADVERBIAL_PREPS and _next2(words, idx) in _LOGO_ADVERBIAL_HEADS)


def _resolve_logo(words: list, idx: int) -> str:
    """Return "logotype" (the clipping of logotipo) in these frames, and "soon" otherwise.

    - A word of `logo_noun_prev_strong.voc` right before it (a contracted preposition, or a bare
      article that no quem, não or nunca precedes: "Quem o logo vê" has a clitic).
    - A word of `logo_noun_prev_weak.voc` right before it. That word can be a pronoun ("O outro
      logo respondeu", "Liguei ao outro logo depois"), so the noun needs the end of the clause,
      "de", or a verb of `logo_clause_copulas.voc` after the word. "um", "uma" and a possessive
      inside a clause need none of them ("Criei um logo para a loja"). An adverbial after the word ("logo depois",
      "logo a seguir", "logo de manhã") always leaves the adverb.
    - "da", "do" or "de" and an owner noun after it ("o logo da marca").

    A punctuation mark on the word before blocks the cues. The adverb is the default: "logo o
    João", "até logo", "logo que", "logo depois", "para logo".
    """
    bare = words[idx] == _strip(words[idx])
    next_word = _next(words, idx)
    prev_word = _prev(words, idx)
    if idx and words[idx - 1][-1] not in _PUNCT_END:
        if prev_word in _LOGO_STRONG:
            if prev_word not in _LOGO_ARTICLES or _prev2(words, idx) not in _CLITIC_BEFORE_ARTICLE:
                return "logotype"
        elif prev_word in _LOGO_WEAK and not _logo_adverbial_after(words, idx):
            if prev_word in _LOGO_INSIDE_CLAUSE and not _group_opens_clause(words, idx):
                return "logotype"
            if (words[idx][-1] in _PUNCT_END or idx + 1 == len(words) or next_word in _DE_FORMS
                    or next_word in _LOGO_COPULAS):
                return "logotype"
    if bare and next_word in _DE_FORMS and _next2(words, idx) in _LOGO_OWNERS:
        return "logotype"
    return "soon"


_META_BEFORE_QUE = voc("meta_verb_before_que")
_META_TRIGGERS = voc("meta_subjunctive_triggers")
_META_SUBJECTS = voc("meta_subject_clitics")
_META_OBJECTS = voc("meta_imperative_objects")
_META_ADVERBS = voc("meta_verb_adverbs")
_META_NOUN_NEXT = voc("meta_noun_next") | _COPULA
_META_DEMONSTRATIVES = voc("meta_imperative_demonstratives")
_META_LOCATIVES = voc("meta_imperative_locatives")
_META_QUE_NEXT = voc("meta_que_verb_next")


def _clause_start(words: list, idx: int) -> bool:
    return idx == 0 or words[idx - 1][-1] in ".!?:"


def _subject_of_que(words: list, idx: int) -> bool:
    """Return True when "que" stands one or two tokens before a subject that ends at *idx*:
    "que Portugal meta", "que o ministro meta". A determiner or adjective right before the word
    ("que a nova meta") makes it a noun."""
    if _prev(words, idx) in DET | _PRENOMINAL_ADJ:
        return False
    for k in (2, 3):
        if idx >= k and _strip(words[idx - k]) == "que" \
                and not any(w[-1] in _PUNCT_END for w in words[idx - k:idx]):
            return True
    return False


def meta_verb_frame(words: list, idx: int) -> bool:
    """Return True when the form of "meta" at *idx* is a verb form by its frame alone.

    - "que" stands right before it, no sentence starts there, and the word before "que" is a word
      of `meta_verb_before_que.voc` (a conjunction or a verb of wish or order) or an enclitic
      ("disse-lhe que meta"), and the word after the form is one that a verb governs, from
      `meta_que_verb_next.voc` ("Espero que meta juízo", "Quero que meta o carro"). After "e",
      a comma, a verb or a copula the form is the noun ("É importante que meta e prazo estejam
      claros").
    - It opens a clause before a pronoun of `meta_imperative_demonstratives.voc` ("Meta isso na
      cabeça") that no copula or auxiliary follows, before a locative of
      `meta_imperative_locatives.voc` and an article ("Meta aí o dedo"), or, after a comma, a
      semicolon or a colon, before an article.
    - A mark on the form leaves the noun.
    """
    if words[idx] != _strip(words[idx]):
        return False
    next_word = _next(words, idx)
    if _prev(words, idx) == "que" and idx > 1 and words[idx - 2][-1] not in _PUNCT_END:
        before = _prev2(words, idx)
        if next_word == "a" and _next2(words, idx).endswith(_INFINITIVE_END):
            return False
        return (before in _META_BEFORE_QUE or before.startswith("-")) and next_word in _META_QUE_NEXT
    if idx == 0 or words[idx - 1][-1] in ".,;:!?":
        if next_word in _META_DEMONSTRATIVES:
            return _next2(words, idx) not in _COPULA | AUX_VERBS
        if next_word in _META_LOCATIVES:
            return _next2(words, idx) in _META_OBJECTS
        return idx > 0 and words[idx - 1][-1] in ",;:" and next_word in _META_OBJECTS
    return False


def _resolve_meta(words: list, idx: int) -> str:
    """Return "put_subj" (the present subjunctive or formal imperative of meter, closed e) when
    one of these holds, and "goal" (open e) otherwise:

    - a subject pronoun, a clitic, a trigger of `meta_subjunctive_triggers.voc` or a word of
      `meta_verb_adverbs.voc` stands right before it;
    - "que" and a subject of one or two tokens stand before it, and no word of
      `meta_noun_next.voc` and no copula follows;
    - an enclitic follows it, or `meta_verb_frame` holds;
    - it opens a clause before an article of `meta_imperative_objects.voc`.
    """
    prev_word, prev2 = _prev(words, idx), _prev2(words, idx)
    if enclitic_after(words, idx) or meta_verb_frame(words, idx):
        return "put_subj"
    if idx and words[idx - 1][-1] not in _PUNCT_END:
        if prev_word in _META_SUBJECTS | _META_TRIGGERS | _META_ADVERBS:
            return "put_subj"
    bare = words[idx] == _strip(words[idx])
    if _clause_start(words, idx) and bare and _next(words, idx) in _META_OBJECTS:
        return "put_subj"
    if bare and _subject_of_que(words, idx) and _next(words, idx) not in _META_NOUN_NEXT:
        return "put_subj"
    return "goal"


_PERCEBE_NOUN_PREV = voc("percebe_noun_prev")
_PERCEBE_VERB_SUBJECTS = voc("percebe_verb_subjects")
_PERCEBE_FOOD_VERBS = voc("percebe_food_verbs")
_PERCEBE_CONTAINERS = voc("percebe_food_containers")
_PERCEBE_FOOD_NEXT = voc("percebe_food_next")
_PERCEBE_PREPS = voc("percebe_noun_preps")


_PERCEBE_AFTER = voc("percebe_clause_after")


_PERCEBE_QUEM_FILLERS = voc("percebe_quem_fillers")


def _verb_of_quem_clause(words: list, verb_idx: int) -> bool:
    """Return True when the verb at *verb_idx* has "quem" or "que" before it, with only words of
    `percebe_quem_fillers.voc` between: the next "percebe" is then its own verb ("Quem come
    percebe")."""
    j = verb_idx - 1
    while j >= 0 and words[j][-1] not in _PUNCT_END and _strip(words[j]) in _PERCEBE_QUEM_FILLERS:
        j -= 1
    return j >= 0 and words[j][-1] not in _PUNCT_END and _strip(words[j]) in {"quem", "que"}


def _food_object_frame(words: list, idx: int) -> bool:
    """Return True when what follows "percebe" leaves the food as its meaning: the end of the
    clause, a cooking word, or a word of `percebe_clause_after.voc`. An article, a pronoun, "de", an
    adverb or another word after it can follow the verb, so they do not count."""
    if words[idx][-1] in _PUNCT_END or idx + 1 == len(words):
        return True
    return _next(words, idx) in _PERCEBE_AFTER


def _resolve_percebe(words: list, idx: int) -> str:
    """Return "barnacle" (closed e) after an article, determiner or numeral of
    `percebe_noun_prev.voc` (not "ele o percebe"), after a preposition of
    `percebe_noun_preps.voc` ("sopa de percebe"), after a food verb when `_food_object_frame` holds
    ("comi percebe na praia") and "quem" or "que" does not govern that verb, or before a cooking word that no article follows. Any other "percebe"
    is the verb (open e): "tu percebes", "ele percebe", "quem percebe de vinhos", "quem come percebe
    a diferença"."""
    prev_word, prev2 = _prev(words, idx), _prev2(words, idx)
    bare = words[idx] == _strip(words[idx])
    if idx and words[idx - 1][-1] not in _PUNCT_END:
        if prev_word in _PERCEBE_NOUN_PREV and prev2 not in _PERCEBE_VERB_SUBJECTS:
            return "barnacle"
        if prev_word in _PERCEBE_FOOD_VERBS and _food_object_frame(words, idx) \
                and not _verb_of_quem_clause(words, idx - 1):
            return "barnacle"
        if prev_word in _PERCEBE_PREPS or prev_word == "de" and prev2 in _PERCEBE_CONTAINERS:
            return "barnacle"
    if bare and _next(words, idx) in _PERCEBE_FOOD_NEXT and _next2(words, idx) not in _PERCEBE_NOUN_PREV:
        return "barnacle"
    return "perceive"


_DEMOS_SKIP = {"nós", "não", "nunca", "também", "sempre"}
_DEMOS_DIRECT = voc("demos_subjunctive_direct")
_DEMOS_BEFORE_QUE = voc("demos_subjunctive_before_que")


def _resolve_demos(words: list, idx: int) -> str:
    """Return "give_subj" (closed e) when a subjunctive trigger governs "demos": a word of
    `demos_subjunctive_direct.voc` ("talvez demos"), or "que" after a word of
    `demos_subjunctive_before_que.voc` ("para que demos"). Nós, não and a few adverbs may stand
    between. Any other "demos" is the preterite (open e): "ontem demos", "disse que demos"."""
    j = idx - 1
    while j >= 0 and words[j][-1] not in _PUNCT_END and _strip(words[j]) in _DEMOS_SKIP:
        j -= 1
    if j < 0 or words[j][-1] in _PUNCT_END:
        return "gave"
    trigger = _strip(words[j])
    if trigger in _DEMOS_DIRECT:
        return "give_subj"
    if trigger != "que" or j == 0:
        return "gave"
    before = _strip(words[j - 1])
    pair = f"{_strip(words[j - 2])} {before}" if j > 1 else ""
    return "give_subj" if before in _DEMOS_BEFORE_QUE or pair in _DEMOS_BEFORE_QUE else "gave"


def _resolve_forma_round(words: list, idx: int) -> bool:
    """Return True for "uma forma redonda de/para ..." or at the clause end: a
    round baking tin. "A forma do produto é redonda" is the shape."""
    return (_prev(words, idx) in {"uma", "numa", "outra", "duma"} and _next(words, idx) == "redonda"
            and _prev2(words, idx) not in _TER_COPULA
            and (_next2(words, idx) in {"de", "para"} or idx + 2 == len(words)
                 or words[idx + 1][-1] in ".!?"))


def _resolve_molho(words: list, idx: int) -> str:
    """Return BUNDLE (open ɔ, "um molho de chaves") or SAUCE (closed o) for the
    noun "molho". The verb molhar reaches here as pos=VERB, which maps to
    bundle upstream. Bundle needs an explicit bundled thing; sauce is the default.
    """
    next_word = _next(words, idx)
    next2 = _next2(words, idx)
    if next_word == "de" and next2 in _BUNDLE_THINGS:              # "molho de chaves/lenha"
        return "bundle"
    if (next_word == "de" and next2 in _BUNDLE_AMBIG                # "colhi um molho de salsa"
            and any(v in _BUNDLE_VERBS for v in _left(words, idx, 4))):
        return "bundle"
    return "sauce"


def _resolve_by_cues(word: str, words: list, idx: int) -> str:
    return _best_by_cues(word, words, idx)[0]


def _best_by_cues(word: str, words: list, idx: int) -> tuple:
    """Return (sense, score) for *word*: the sense whose :data:`bifonia.cues.SENSE_CUES` cue list
    scores highest with :func:`cue_score`, or the rule's default when none scores.

    A cue with ``requires_prev`` counts only when the token before the homograph
    is that word (the "de" in "de cor"). A cue with ``frame`` counts only its voc
    word right after a frame word ("forma de bolo").
    """
    rule = SENSE_CUES[word]
    best, best_score = rule.default, 0
    for cue in rule.cues:
        if cue.requires_prev is not None and _prev(words, idx) != cue.requires_prev:
            continue
        if cue.frame is not None:
            # Punctuation between the words breaks the frame ("forma, de bolo").
            hit = (words[idx] == _strip(words[idx])
                   and idx + 1 < len(words) and words[idx + 1] in cue.frame
                   and _fold(_next2(words, idx)) in _folded(voc(cue.voc)))
            score = 2 if hit else 0
        else:
            score = _cue_score(words, idx, _folded(voc(cue.voc)))
        if score > best_score:
            best, best_score = cue.sense, score
    return best, best_score


# Same-POS words whose resolution needs more than a cue competition.
# The NOUN of "tola" is the head or the tola hardwood, one slug; the foolish
# adjective carries NOUN too, but the POS scorer sends it to ADJ.
_SENSE_RESOLVERS = {"sede": _resolve_sede, "molho": _resolve_molho, "este": _resolve_este,
                    "apoio": _resolve_noun_or_1sg("support", "back", clause_initial=True),
                    "rodo": _resolve_noun_or_1sg("squeegee", "turn", clause_initial=True),
                    "bolo": _resolve_noun_or_1sg("cake", "devise", noun_next=frozenset(_DE_FORMS)),
                    "tropeço": _resolve_noun_or_1sg("stumble", "trip"),
                    "aposto": _resolve_noun_or_1sg("apposition", "bet", clause_initial=True,
                                                   extra_start=frozenset({"que"})),
                    "boto": _resolve_noun_or_1sg("dolphin", "put"),
                    "esgoto": _resolve_noun_or_1sg("sewer", "drain"),
                    "esposo": _resolve_noun_or_1sg("spouse", "espouse"),
                    "modelo": _resolve_noun_or_1sg("model", "mould"),
                    "namoro": _resolve_noun_or_1sg("courtship", "date"),
                    "nego": _resolve_noun_or_1sg("guy", "deny", clause_initial=True),
                    "interesse": _resolve_interesse,
                    "controlo": _resolve_noun_or_1sg("control", "oversee", clause_initial=True, after_neg=True),
                    "reembolso": _resolve_noun_or_1sg("refund", "reimburse", clause_initial=True, after_neg=True),
                    "concerto": _resolve_noun_or_1sg("concert", "arrange", clause_initial=True, after_neg=True),
                    "endereço": _resolve_noun_or_1sg("address", "direct", clause_initial=True, after_neg=True),
                    "segredo": _resolve_noun_or_1sg("secret", "whisper", clause_initial=True, after_neg=True),
                    "demos": _resolve_demos,
                    "logo": _resolve_logo, "meta": _resolve_meta, "percebe": _resolve_percebe,
                    "cerca": _resolve_cerca,
                    "tola": lambda words, idx: "head"}


# Words whose sense comes from the context alone: the POS scorer reads a bare noun as a
# 1sg verb in a sentence with a speaker word.
_CUE_ONLY = frozenset({"apoio", "rodo", "bolo", "tropeço", "cerca", "este", "aposto", "boto",
                       "esgoto", "esposo", "interesse", "modelo", "namoro", "nego",
                       "controlo", "reembolso", "concerto", "endereço", "segredo",
                       "logo", "meta", "percebe"})


def resolve_sense(word: str, words: list, idx: int, pos: str) -> str:
    """Return the meaning slug for *word* at *idx*, given its guessed *pos*.

    When *pos* maps to one sense this is a lookup. A *pos* the word lacks falls
    back to its DEFAULT_POS, then to the senses of its first POS. Several senses
    go to the SENSE_CUES competition, a hand-written resolver, or the first sense.
    """
    if word in _CUE_ONLY:
        return _SENSE_RESOLVERS[word](words, idx)
    if word == "sede":
        return "be" if _sede_is_imperative(words, idx) else _resolve_sede(words, idx)
    if word == "forma" and (_resolve_forma_round(words, idx) or forma_is_mould_compound(words, idx)):
        return "mould"
    senses = POS_SENSES.get(word, {}).get(pos)
    if not senses:
        senses = POS_SENSES.get(word, {}).get(DEFAULT_POS.get(word, ""))
    if not senses:
        senses = next(iter(POS_SENSES.get(word, {}).values()), [None])
    if len(senses) == 1:
        return senses[0]
    if word in SENSE_CUES:
        return _resolve_by_cues(word, words, idx)
    resolver = _SENSE_RESOLVERS.get(word)
    return resolver(words, idx) if resolver else senses[0]


_COURT_PLURAL_CUES = voc("court_plural_cues")


def court_cue(words: list, idx: int) -> bool:
    """Return True when a word of `court_plural_cues.voc` is the next or the second next token."""
    return _next(words, idx) in _COURT_PLURAL_CUES or _next2(words, idx) in _COURT_PLURAL_CUES


def mould_purpose_verb(words: list, idx: int) -> bool:
    """Return True for "formas para" and a verb of `bake_purpose.voc` ("formas para assar"): the
    singular rule reads it as the mould, and the plural does not take that evidence."""
    return _next(words, idx) == "para" and _next2(words, idx) in _BAKE_PURPOSE


def mould_plural_cue(words: list, idx: int) -> bool:
    """Return True for "formas de/para" and a noun of `bakeware.voc`: "em formas de gelo" is a
    plural of the mould, not the idiom "em forma de". A verb ("formas para assar") gives no cue."""
    return _next(words, idx) in {"de", "para"} and _next2(words, idx) in _BAKEWARE


def sense_evidence(word: str, words: list, idx: int, pos: str, pos_evidence: bool) -> bool:
    """Return True when :func:`resolve_sense` chose by a rule or cue, and False when it fell back
    to the first sense, the default of a cue rule, or a tie. *pos_evidence* is the evidence
    of the POS from :func:`bifonia.scoring.pos_with_evidence`."""
    if word in _CUE_ONLY:
        return SENSE_POS[word][_SENSE_RESOLVERS[word](words, idx)] != DEFAULT_POS[word]
    if word == "forma" and (_resolve_forma_round(words, idx) or forma_is_mould_compound(words, idx)):
        return True
    senses = POS_SENSES.get(word, {}).get(pos)
    if not senses:
        return False
    if len(senses) == 1:
        return pos_evidence
    if word in SENSE_CUES:
        return _best_by_cues(word, words, idx)[1] > 0
    if word == "corte":
        return court_cue(words, idx)
    if word == "sede":
        seat, thirst = _sede_scores(words, idx)
        return seat != thirst
    return False
