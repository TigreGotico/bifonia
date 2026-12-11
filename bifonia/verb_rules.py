"""
Context score of the VERB reading of a homograph.

Sources for "fora": the Formulário Ortográfico 1943, rule 14.ª, "Emprega-se o
acento circunflexo como diferencial ou distintivo no e e no o fechados da
sílaba tônica das palavras que estão em homografia com outras em que são
abertos ... fôra (v.) e fora (adv. interj. ou s.m.)"; the Acordo Ortográfico
1945, "fora (ô), flexão de ser e ir, e fora (ó), advérbio, interjeição e
substantivo"; Priberam (https://dicionario.priberam.org/fora), "fora |ó| ...
advérbio"; Infopédia (https://www.infopedia.pt/dicionarios/lingua-portuguesa/fora),
"fora fo.ra ˈfɔrɐ advérbio".
"""

from bifonia.data import AUX_VERBS, DET, NUMERIC, PRON, QUANT, STOPPABLE_THINGS
from bifonia.text import looks_verb as _looks_verb, strip_punct as _strip
from bifonia.vocab import voc
from bifonia.initial_noun import initial_noun_head
from bifonia.context import (
    _ADVERBIAL_DE, _ADV_BRIDGE, _ARTICLES, _COMPLEMENT_PREPS, _COPULA, _DET_QUANT,
    _DE_CONTRACTIONS, _ENCLITICS, _EVALUATIVE_ADJ, _FUNC_EXTRA, _FUNC_WORDS, _NEG_ADV,
    _PASSIVE_AUX, _POR_CONTRACTIONS, _POST_VERB_ADVERBS, _PRENOMINAL_ADJ, _TEMPORAL_CONJ,
    _TRANS_VERB, _is_infinitive, _is_participle, _is_verb_form, _left,
    _list_item, _next, _next2, _prev, _prev2, _right,
)


_CONJ_SUBJ       = voc("conj_subjunctive")  # subjunctive-introducing conjunctions
_MASC_DET     = voc("masc_det")
_CUT_NOUNS    = voc("cut_context")
_COLHER_CTRL  = voc("colher_control_verbs")
_COLHER_ASPECT = voc("colher_aspect_verbs")
_COLHER_LIST_GOVERNORS = _COLHER_ASPECT | voc("colher_list_governors")
_PARA_VERB_NEXT = voc("para_verb_next")
_OPTATIVE_ADV = voc("optative_adv")     # talvez/oxalá/tomara → present subjunctive
_FIRST_PERSON_NOUNS = voc("first_person_nouns")
_TIME_ADV = voc("time_adverbs")
_PARA_PREV_SUBJ = voc("para_prev_subj")
_DEMONSTRATIVE_SUBJ = {"isto", "isso", "aquilo", "tudo", "ninguém", "nada", "alguém"}
_PREP_GOVERNING = voc("prep_governing")
_LOCATIVE_CONTRACTIONS = voc("locative_contractions")
# "fora": cues of the pluperfect of ser/ir (closed o) against the adverb (open ɔ)
_FORA_VERB_PREV = voc("fora_verb_prev")
_FORA_ADVERB_PREV = voc("fora_adverb_prev")
_FORA_ADVERB_NEXT = voc("fora_adverb_next")
_FORA_BRIDGE = voc("fora_bridge_adverbs")
# contracted prep+article forms ("no", "à", "do", …)
_CONTRACTED_DET = voc("contracted_det")
# Quantifiers that follow their noun ("o peso todo").
_POSTPOSED_QUANT = {"todo", "toda", "todos", "todas", "mesmo", "mesma", "inteiro", "inteira"}
# A contracted preposition opens a prepositional phrase, not a subject.
_SUBJ_DET = DET - _LOCATIVE_CONTRACTIONS
# Words that make a following "colher" the spoon noun.
_COLHER_DET = DET | QUANT | NUMERIC | _POR_CONTRACTIONS
# "sede": plural endings of a predicative after the 2pl imperative
# ("bem-vindos", "felizes", "bons"). The noun is singular, so a plural
# word after it cannot modify it.
_SEDE_IMPERATIVE_ENDINGS = ("os", "as", "es", "ais", "éis", "óis", "ns")
_SEDE_ADVERBS = voc("sede_imperative_adverbs")
_GOZO_EXCL_PREV = DET | QUANT | _PREP_GOVERNING
_DET_QUANT_PRON_FUNC = DET | QUANT | PRON | _FUNC_EXTRA
_DET_QUANT_PREP_TRANS = DET | QUANT | _COMPLEMENT_PREPS | _TRANS_VERB
_COMPLEMENT_PREPS_PARA = _COMPLEMENT_PREPS | {"para", "a", "ao", "à"}
_FUNC_PREP = _FUNC_WORDS | _PREP_GOVERNING
_SUBJ_PRON = PRON | _DEMONSTRATIVE_SUBJ


def _fora_is_verb(words: list, idx: int) -> bool:
    """Return True when "fora" is the pluperfect of ser or ir (closed fôra).

    The adverb, preposition and interjection (open fóra) are the frequent
    reading, so the verb needs one of these cues:

    - a past participle after it, perhaps after an adverb: the pluperfect
      passive ("assim fora decidido", "fora então construída");
    - a subject pronoun, a proclitic, a relative, the conditional "se" or a
      negation before it, perhaps before an adverb ("se ela fora rica", "lhe
      fora dito", "o homem que fora", "ele já fora rei", "nunca fora tão
      feliz");
    - a clause-initial definite article and noun before it ("O dia fora
      longo"). An indefinite one opens a span of time ("Uma semana fora
      cansou-o").

    A preposition or "lá"/"cá" before it ("para fora", "lá fora") and "de" or a
    contraction of "de" after it ("fora de casa", "fora daqui") mark the
    adverb whatever else is near. An enclitic pronoun after it marks the verb,
    because only a verb hosts one ("fora-lhe dito", "fora-se embora").
    Punctuation after the word before it breaks the cue of that word ("que,
    fora a Netflix, …").
    """
    prev_word = _prev(words, idx)
    next_word = _next(words, idx)
    if next_word.startswith("-") and next_word[1:] in _ENCLITICS:
        return True
    if prev_word in _FORA_ADVERB_PREV or next_word in _FORA_ADVERB_NEXT:
        return False
    j = idx + 1
    while j < len(words) - 1 and j - idx <= 2 and words[j][-1:] not in ".,;:!?" and (
            _strip(words[j]) in _FORA_BRIDGE or _strip(words[j]).endswith("mente")):
        j += 1
    if j < len(words) and _is_participle(_strip(words[j])):
        return True
    subject, gap = prev_word, 1
    if prev_word in _FORA_BRIDGE and idx > 1:
        subject, gap = _prev2(words, idx), 2              # "ele já fora rei"
    if subject in _FORA_VERB_PREV and not any(
            w[-1:] in ".,;:!?" for w in words[idx - gap:idx]):
        return True
    clause_start = idx == 2 or (idx > 2 and words[idx - 3][-1:] in ".,;:!?")
    return (clause_start and _prev2(words, idx) in _ARTICLES
            and words[idx - 1][-1:] not in ".,;:!?"
            and prev_word not in _DET_QUANT_PRON_FUNC)


def _sede_is_imperative(words: list, idx: int) -> bool:
    """Return True when "sede" is the 2pl imperative of «ser»: the pronoun
    "vós", "ambos"/"todos", or a plural predicative follows it ("Sede
    bem-vindos.", "Sede felizes.", "Sede sempre justos."). Adverbs of
    sede_imperative_adverbs.voc between them are skipped. A determiner or a
    contraction of "de" after it ("Sede da empresa") is a noun frame, a singular
    word ("Sede mais nova do partido") modifies the noun, and a punctuation mark
    on the word ("Que sede! Todos ...", "Sede, fortes e unidos") ends the frame. A singular predicative
    ("Sede feliz.") is not covered: it cannot be told from a noun modifier.
    The imperative opens its clause: after any other word ("mudou a sede duas
    vezes", "Tenho sede todos os dias") the word is the noun.
    """
    if words[idx][-1:] in ".,;:!?":
        return False
    if idx and words[idx - 1][-1:] not in ".,;:!?":
        return False
    pos = idx + 1
    while pos < len(words) and _strip(words[pos]).lower() in _SEDE_ADVERBS:
        pos += 1
    nxt = _strip(words[pos]).lower() if pos < len(words) else ""
    if nxt in {"vós", "ambos", "todos"}:
        return True
    return bool(nxt) and nxt not in _DET_QUANT and nxt not in _DE_CONTRACTIONS \
        and nxt.endswith(_SEDE_IMPERATIVE_ENDINGS)


def _after_opening_time_adverb(words: list, idx: int) -> bool:
    """Return True if only time adverbs stand between a clause start (or "que")
    and *idx*: "Hoje apelo", "A seguir troco", "disse que hoje sossego"."""
    i = idx - 1
    skipped = False
    while i >= 0 and _strip(words[i]) in _TIME_ADV and words[i][-1] not in ".,;:!?":
        if _strip(words[i]) == "seguir":
            if i == 0 or words[i - 1] != "a":
                return False
            i -= 1
        skipped = True
        i -= 1
    if not (skipped and (i < 0 or words[i][-1] in ".,;:!?" or words[i] == "que")):
        return False
    return not _subject_predicate_follows(words, idx)


def _subject_predicate_follows(words: list, idx: int) -> bool:
    """Return True if the word at *idx* is a bare subject noun: a copula, a
    finite verb or an adjective follows it ("Hoje jogo é às oito", "Agora
    governo novo toma posse", "Amanhã jogo começa cedo")."""
    if words[idx][-1] in ".,;:!?":
        return False
    nxt = _next(words, idx)
    if nxt in _COPULA or nxt in AUX_VERBS:
        return True
    # "melhor"/"pior" after a 1sg verb are comparative adverbs: "Hoje jogo melhor".
    if not nxt or nxt in _FUNC_WORDS or nxt in _PREP_GOVERNING or nxt in ("melhor", "pior"):
        return False
    if _looks_verb(nxt) or nxt in _PRENOMINAL_ADJ or nxt in _EVALUATIVE_ADJ:
        return True
    # A modifier and then the verb: "esforço físico é", "apelo popular surgiu".
    if words[idx + 1][-1] not in ".,;:!?" and _is_verb_form(_next2(words, idx)):
        return True
    # A present-tense verb and then an adverb: "jogo começa cedo".
    return nxt[-1] in "ae" and _next2(words, idx) in _POST_VERB_ADVERBS


# After these, "a" is the clitic before the infinitive ("depois de a colher").
_CLITIC_PREPS = {"de", "para", "sem", "até", "por", "após", "ao"}


def _governed_by_a_verb(words: list, idx: int) -> bool:
    """Return True when one of the 3 words before the "a" of "a colher" governs
    "a" + infinitive. Enclitic tokens ("-lhe") do not count as words."""
    pos = [i for i in range(idx - 2, max(idx - 8, -1), -1) if not words[i].startswith("-")][:3]
    return any(_strip(words[i]) in _COLHER_LIST_GOVERNORS for i in pos)


def _noun_list_after(words: list, idx: int) -> bool:
    """Return True when "DET NOUN" after *idx* is a list item: the noun ends the
    sentence or a list item, or "e", "ou" or "nem" follows it. A word after the noun
    ("a avó cozinhou") makes it the subject of a new clause."""
    j = idx + 2
    if j < len(words) and _strip(words[j]) in _DET_QUANT:
        j += 1
    if j >= len(words) or _is_infinitive(_strip(words[j])):
        return False
    return j + 1 == len(words) or words[j][-1:] in ".,;:!?" or _strip(words[j + 1]) in ("e", "ou", "nem")


def score_verb(words: list, idx: int, tail: str = "") -> int:
    word = words[idx]
    prev_word = _prev(words, idx)
    next_word = _next(words, idx)
    prev2_word = _prev2(words, idx)

    # The adverb is the default reading of "fora"; only a cue of the pluperfect
    # of ser/ir overrides it, so the generic signals below do not apply.
    if _strip(word) == "fora":
        return 8 if _fora_is_verb(words, idx) else 0

    next2_word = _next2(words, idx)
    # The infinitive tests read the raw token, as a direct caller may pass glued
    # quotes: _is_infinitive("comer»") is False, _is_infinitive("comer") is True.
    next2_raw = words[idx + 2] if idx + 2 < len(words) else ""
    score = 0

    # Sentence-initial, so no article before it: likely a 1st-person verb.
    # "sede" is a 2pl imperative, not a 1sg form, so the cue fires for it
    # only in the imperative frame (see _sede_is_imperative): a bare
    # sentence-initial noun ("Sede social ...", "Sede de poder ...")
    # must not take it. initial_noun_head does not cover "sede" (it is
    # not in initial_nouns.voc), so the gate is needed even with it.
    if idx == 0 and not initial_noun_head(words, idx) or _after_opening_time_adverb(words, idx):
        if word != "sede" or _sede_is_imperative(words, idx):
            score += 3

    # A mid-sentence imperative after a comma or colon: "Por favor, sede
    # bem-vindos.", "Ele disse: Sede bem-vindos."
    if (word == "sede" and idx > 0 and _sede_is_imperative(words, idx)
            and words[idx - 1][-1:] in ",:"):
        score += 4

    if prev_word in PRON:
        score += 5
        if idx == 1:
            score += 2

    # A 1sg form (choro, começo, acordo) with no determiner, transitive verb or
    # complement preposition before it is a verb: the noun needs a determiner
    # ("o choro"), and "tem choro fácil" or "de peso" are noun objects.
    if (idx > 0
            and prev_word not in _DET_QUANT
            and prev2_word not in _DET_QUANT
            and prev_word not in _TRANS_VERB
            and prev_word not in _COMPLEMENT_PREPS):
        if word in _FIRST_PERSON_NOUNS:
            score += 2

    # A 1sg form + a complement preposition + a pronoun ("gosto de ti", "olho
    # para ti", "rio de mim").
    if (word in _FIRST_PERSON_NOUNS
            and next_word in _COMPLEMENT_PREPS_PARA
            and next2_word in PRON
            and prev_word not in _DET_QUANT_PREP_TRANS):
        score += 5

    # An enclitic hyphenated onto it ("torno-me", "fá-lo") marks a finite verb.
    # The tokenizer keeps the hyphen, which rules out the article and preposition
    # readings of o/a/nos/vos. "para se/me/te" is the preposition + a proclitic.
    if word != "para" and next_word.startswith("-") and next_word[1:] in _ENCLITICS:
        score += 4

    # A determiner after it opens a direct object. Excluded: "para o/a" (the
    # preposition); the contracted forms, which open a prepositional phrase ("seco
    # no verão", "gozo na prática"); a postposed quantifier ("o peso todo"); and
    # "posto a [infinitive]", the participle of "pôr" with an infinitive, where
    # "a" is no article ("começo a [inf]" is still a verb + object).
    posto_inf = word == "posto" and next_word == "a" and _is_infinitive(next2_raw)
    if (word != "para" and next_word in _DET_QUANT and next_word not in _CONTRACTED_DET
            and next_word not in _POSTPOSED_QUANT and not posto_inf):
        score += 3
    elif idx == 0 and next_word in _DE_CONTRACTIONS and not initial_noun_head(words, idx):
        score += 1

    # The verb bucket of "corte" is the cut (a masculine noun) and the
    # subjunctive of «cortar», both open ɔ. The royal court is only feminine, so
    # a masculine determiner («o/do/no corte») decides.
    if word == "corte" and prev_word in _MASC_DET:
        score += 10
    # Cut terms within 2 tokens: "um corte profundo", "corte de cabelo".
    if word == "corte" and any(w in _CUT_NOUNS for w in _left(words, idx, 2) + _right(words, idx, 2)):
        score += 4

    if prev_word in _TEMPORAL_CONJ:
        score += 2
    # "salvo" before a bare noun is the preposition ("salvo erro"), not the
    # conjunction ("salvo se").
    if prev_word in _CONJ_SUBJ and prev_word != "salvo":
        score += 4

    # A sentence-initial interrogative or exclamative "que" + a noun, alone or
    # before a finite verb: "Que jogo!", "Que jogo jogas?", "Que almoço há hoje?".
    # A comma after it keeps the verb: "Que jogo, perguntas?".
    if idx == 1 and prev_word == "que" and tail != "," and (
            not next_word and tail in ("?", "!")
            or words[-1][-1:] in "?!" and (
                next_word == "há"
                or next_word not in _FUNC_PREP
                and (_is_verb_form(next_word)
                     or next_word.endswith(("as", "es", "ês", "ens", "am", "em", "mos", "ste"))))):
        score -= 9

    # Negation or frequency adverb before it: "não gosto", "nunca sobre".
    if prev_word in _NEG_ADV:
        score += 4

    # Past or subjunctive of "ser" before it: a passive participle. Copular and
    # active forms stay out ("tem gosto", "é sobre X").
    if prev_word in _PASSIVE_AUX:
        score += 4

    if word == "para" and _is_infinitive(next_word):
        score -= 5

    # "pára": a stoppable thing (vehicle, machine, bodily process) as its subject
    # or object.
    if word == "para":
        if any(w in STOPPABLE_THINGS for w in _left(words, idx, 4)):
            score += 4
        if next_word in STOPPABLE_THINGS:
            score += 3
        # "pára o/a [STOPPABLE]"; after a clause-initial subject also "Isto pára
        # todos os relógios" ("Dei isto para todos os carros" is the preposition).
        obj = _right(words, idx, 3)
        if obj[:1] in (["todos"], ["todas"]) and prev_word in _SUBJ_PRON \
                and (idx == 1 or words[idx - 2][-1:] in ".,;:!?"):
            obj = obj[1:]
        if len(obj) > 1 and obj[0] in _ARTICLES \
                and (obj[1] in STOPPABLE_THINGS or obj[1][-1:] == "s" and obj[1][:-1] in STOPPABLE_THINGS):
            score += 3
        # "para a meio": stops halfway
        if next_word == "a" and next2_word == "meio":
            score += 4

    # A list item is a noun or an adjective, not a 1sg verb ("e colher
    # amostras," is an infinitive).
    if _list_item(words, idx) and not _is_infinitive(word):
        score -= 3

    # An infinitive before it, in the same clause ("Depois de nadar, seco…" is
    # two clauses).
    prev_raw = words[idx - 1] if idx > 0 else ""
    if _is_infinitive(prev_word) and not (prev_raw and prev_raw[-1] in ".,;:!?"):
        score -= 5

    # The word itself is an infinitive, unless a determiner makes it a noun
    # ("a colher", the spoon).
    if _is_infinitive(word) and prev_word not in _DET_QUANT:
        score += 5
    # A control verb 2 to 4 tokens before "a colher" ("começou a colher"), unless
    # an infinitive sits between them ("aprendeu a usar a colher").
    left4 = _left(words, idx, 4)
    control_a = word == "colher" and prev_word == "a" \
        and not (_is_infinitive(prev2_word) and prev2_word not in _COLHER_CTRL) \
        and any(w in _COLHER_CTRL for w in left4[1:])
    if control_a:
        score += 6
    aspect_a = word == "colher" and prev_word == "a" and not _is_infinitive(prev2_word) \
        and any(w in _COLHER_ASPECT for w in left4[1:])
    # "a colher o/os X" (to harvest the X), against "a colher de X" (the spoon).
    # A verb that takes "a" + infinitive before it keeps the harvest. Ungoverned,
    # "a colher" is the spoon before a comma that opens a noun list ("Não a
    # colher, a casa", "Dá-me a colher, a faca e o garfo") and before "muito"
    # plus an adjective or a verb that ends its clause with a comma ("Nunca a
    # colher muito grande", "Quando a colher muito cresce, paro").
    no_object = prev2_word not in _CLITIC_PREPS and (
        tail == "," and _noun_list_after(words, idx)
        or next_word == "muito" and (
            next2_word in _EVALUATIVE_ADJ or next2_word in _PRENOMINAL_ADJ
            or _is_verb_form(next2_word)
            or next2_word.endswith(("e", "es")) and words[idx + 2][-1:] == ","))
    if word == "colher" and prev_word == "a" and next_word in _DET_QUANT \
            and next_word not in _CONTRACTED_DET \
            and (control_a or aspect_a or not no_object or _governed_by_a_verb(words, idx)):
        score += 6
    # "colher de manhã/madrugada/noite": a time or manner adverbial after "de"
    # hangs on the infinitive. A determiner before "colher" marks the spoon
    # noun, unless that "a" is the infinitive marker after a control verb.
    if word == "colher" and next_word == "de" and next2_word in _ADVERBIAL_DE \
            and (control_a or aspect_a or prev_word not in _COLHER_DET):
        score += 6

    # "DET NOUN VERB": a subject determiner two places back.
    if prev2_word in _SUBJ_DET:
        score += 3

    if word == "para" and prev_word in _PARA_PREV_SUBJ:
        score += 3

    # "Olho sempre para": the adverb modifies the clause-initial verb before it, so
    # "para" is the preposition. A subject before the adverb keeps the verb: "ele
    # sempre pára", "o carro nunca pára".
    # At the end of the sentence "para" has no object, so it is the verb: "Isso não pára."
    if word == "para" and prev_word in _NEG_ADV and idx >= 2 and next_word \
            and words[idx][-1] not in ".,;:!?":
        before = words[idx - 3] if idx >= 3 else ""
        clause_start = not before or before[-1] in ".,;:!?"
        # An adverb at the clause start and a negation leave no verb before "para",
        # and the subject comes after it: "Aqui nunca para nenhum autocarro." A
        # verbless directive keeps the preposition: "Hoje já para a cama."
        subject = (prev2_word in PRON or prev2_word in _DEMONSTRATIVE_SUBJ
                   or (prev_word in ("não", "nunca", "jamais")
                       and (prev2_word in _POST_VERB_ADVERBS or prev2_word in _TIME_ADV))
                   or _prev(words, idx - 2) in _SUBJ_DET)
        if clause_start and not subject:
            score -= 4 + (3 if prev_word in _PARA_PREV_SUBJ else 0)

    if word == "para":
        # "pára no/durante/após X": NEVER_AFTER_PREP already zeroes ADP; this tips the tie.
        if next_word in _PARA_VERB_NEXT:
            score += 5
        # "para de [infinitive]": stops doing X
        if next_word == "de" and _is_infinitive(next2_raw):
            score += 5
        # "para quando/enquanto": the machine stops when…
        if next_word in _TEMPORAL_CONJ:
            score += 3

    # A -mente adverb after it: "seco rapidamente as mãos".
    if next_word.endswith("mente"):
        score += 3

    # A short adverb between the verb and its object: "seco primeiro as mãos".
    # Prepositions such as "debaixo/antes/depois" are not in the list.
    if next_word in _ADV_BRIDGE and next2_word in _DET_QUANT:
        score += 1

    # "gozo de X" without a determiner or preposition before it is 3sg «gozar de»;
    # "o gozo de", "em gozo de" are the noun.
    if word == "gozo" and next_word == "de" and prev_word not in _GOZO_EXCL_PREV:
        score += 5

    # "sempre sobre um/uma": the verb sobrar (to be left over).
    if word == "sobre" and prev_word == "sempre" and next_word in _DET_QUANT:
        score += 8

    if word == "sobre":
        # A -mente adverb before it ("raramente sobre") modifies a verb.
        if prev_word.endswith("mente"):
            score += 4
        # "Depois de X, sobre Y": what is left after a subtraction.
        left3 = _left(words, idx, 3)
        if "depois" in left3 or "restam" in left3:
            score += 3
        # "talvez sobre", "oxalá sobre": present subjunctive of sobrar.
        if prev_word in _OPTATIVE_ADV:
            score += 6

    return score
