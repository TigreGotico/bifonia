"""Narrow a guessed POS to one meaning slug."""

from bifonia.cues import SENSE_CUES
from bifonia.data import DEFAULT_POS, DET, POS_SENSES
from bifonia.text import (
    cue_score as _cue_score, fold as _fold, folded as _folded, strip_punct as _strip,
)
from bifonia.vocab import voc
from bifonia.context import _ARTICLES, _left, _next, _next2, _prev, _prev2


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
_EAST_CUES  = voc("este_east_cues")         # cardinal points: "este e oeste"
_SEDE_SPEAKER_STATE = voc("sede_speaker_state")
_SEDE_ABSTRACT = ("ção", "são", "mento", "dade", "ência", "ância", "ismo", "tude")


def _resolve_sede(words: list, idx: int) -> str:
    """Return SEAT (HQ, open ɛ) or THIRST (closed e) for "sede".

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
    if prev_word == "com" and _prev2(words, idx) in _SEDE_SPEAKER_STATE:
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
    window = [_strip(words[i]) for i in range(max(0, idx - 3), min(len(words), idx + 4))
              if i != idx]
    seat += sum(w in _SEDE_SEAT for w in window)
    thirst += sum(w in _SEDE_THIRST for w in window)

    if seat > thirst:
        return "seat"
    if thirst > seat:
        return "thirst"
    return "thirst"


def _resolve_este(words: list, idx: int) -> str:
    """Return EAST (open ɛ, "a zona este", "no este do país") or THIS (the
    demonstrative, closed e). A demonstrative is the default: only a head noun
    before it, a "no/ao/do/pelo" before it, "a este de" or a cardinal point
    nearby gives east.
    """
    prev_word = _prev(words, idx)
    if prev_word in _EAST_HEADS or prev_word in {"no", "ao", "do", "pelo", "num"} \
            or prev_word == "a" and _next(words, idx) == "de":
        return "east"
    window = (_strip(w) for i, w in enumerate(words) if abs(i - idx) <= 3 and i != idx)
    return "east" if any(w in _EAST_CUES for w in window) else "this"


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
    """Return the sense of *word* whose :data:`bifonia.cues.SENSE_CUES` cue list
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
    return best


# Same-POS words whose resolution needs more than a cue competition.
# The NOUN of "tola" is the head or the tola hardwood, one slug; the foolish
# adjective carries NOUN too, but the POS scorer sends it to ADJ.
_SENSE_RESOLVERS = {"sede": _resolve_sede, "molho": _resolve_molho, "este": _resolve_este,
                    "tola": lambda words, idx: "head"}


def resolve_sense(word: str, words: list, idx: int, pos: str) -> str:
    """Return the meaning slug for *word* at *idx*, given its guessed *pos*.

    When *pos* maps to one sense this is a lookup. A *pos* the word lacks falls
    back to its DEFAULT_POS, then to the senses of its first POS. Several senses
    go to the SENSE_CUES competition, a hand-written resolver, or the first sense.
    """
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
