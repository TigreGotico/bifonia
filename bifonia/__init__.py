"""
bifonia — Portuguese heterophonic homograph disambiguation.

Identifies the correct IPA pronunciation of words whose spelling is identical
but whose pronunciation depends on their meaning (e.g. *sede* thirst vs seat),
which part of speech alone does not always settle.

Quick start::

    from bifonia import tokenize, is_ambiguous, disambiguate

    sentence = "O autocarro para em frente ao hospital."
    words = tokenize(sentence)
    for i, w in enumerate(words):
        if is_ambiguous(w):
            ipa = disambiguate(words, i)
            print(f"{w} → [{ipa}]")
"""

import re
from functools import cache, partial

from bifonia.data import (
    ADP_IPA, AMBIGUOUS_WORDS, HOMOGRAPHS, NOUNS_IPA, PLURAL_DEFAULT, PLURAL_OF, PLURAL_VERB, PLURAL_VERB_ONLY, POS_SENSES, SENSE_POS,
    context_free_marks, lect_overrides, lect_sense_marks,
)
from bifonia.plurals import governing_gender, second_person, singular_context
from bifonia.model import SenseModel
from bifonia.context import list_head as _scoring_list_head
from bifonia.scoring import guess_pos as _scoring_guess_pos, pos_with_evidence
from bifonia.senses import _CUE_ONLY, NOUN_DEFAULT_WORDS, court_cue, mould_plural_cue, meta_verb_frame, mould_purpose_verb, resolve_sense as _resolve_sense, sense_evidence
from bifonia.version import VERSION_STR
from bifonia.vocab import voc

__version__ = VERSION_STR
__all__ = [
    "tokenize",
    "is_ambiguous",
    "guess_pos",
    "guess_sense",
    "sense_is_sure",
    "disambiguate",
    "add_extra_diacritics",
    "marked_forms",
    "AMBIGUOUS_WORDS",
    "HOMOGRAPHS",
]


# A word and the punctuation after it. That punctuation can follow the closing
# quotes » ” ’ › " ' or the closing brackets ) ] ("Jogo»." or "(Jogo)."); the
# closer itself is not kept.
_NOUN_DEFAULT_PATTERN = "(?:" + "|".join(NOUN_DEFAULT_WORDS) + ")"
_TOKEN = re.compile(r"(-?\w+)(?:[»”’›\"')\]]*([.,;:!?…]+|\s+[—–](?=\s+" + _NOUN_DEFAULT_PATTERN + r"\b)))?")
_WORD = re.compile(r"\w+")


def _tokens(text: str) -> list:
    """Split *text* into the tokens of :func:`tokenize`, in their original case,
    with ``…`` written ``...``. A spaced dash after "não" and before one of the
    five noun-default words (``Não — segredo nenhum``) is written ``,``."""
    tokens = []
    for word, punct in _TOKEN.findall(text):
        if punct.strip() in ("—", "–"):
            punct = "," if word.lower() == "não" else ""
        tokens.append((word + punct).replace("…", "..."))
    return tokens


def tokenize(text: str) -> list:
    """Lowercase and split *text* into word tokens, one per ``\\w+`` match.

    The scorer reads two marks, and neither changes the token count or order, so
    :func:`add_extra_diacritics` can walk the ``\\w+`` matches by position:

    - Trailing ``. , ; : ! ? …`` stays on its token (``"querer,"``) as a clause
      boundary, also after a closing quote or bracket (``"jogo»."`` →
      ``"jogo."``), and ``…`` is written ``...``.
    - The hyphen of an enclitic stays as a leading marker (``"torno-me"`` →
      ``["torno", "-me"]``). It tells the clitic from a homographic article
      (``"torno-o"`` against ``"torno o carro"``), a sure finite-verb signal.

    Each token is lowercased after the split: lowercasing first can split a word
    (``"İ".lower()`` adds a combining dot), and the tokens would no longer align
    with :func:`proper_flags`.
    """
    return [t.lower() for t in _tokens(text)]


_EDGE_PUNCT = ".,;:!?"
# A colon does not end a Portuguese sentence.
_SENTENCE_END = ".!?"


def _strip_edge(token: str) -> str:
    """Strip the edge punctuation and the leading clitic hyphen a token may carry."""
    return token.strip(_EDGE_PUNCT + "-")


def is_ambiguous(word: str) -> bool:
    """Return True if *word* is a known heterophonic homograph."""
    return _strip_edge(word).lower() in AMBIGUOUS_WORDS


def disambiguate(words: list, idx: int, pos: str = None, sense: str = None,
                 postag: str = None) -> str:
    """Return the IPA of the ambiguous word at *idx* of *words* (from :func:`tokenize`).

    The reading is chosen by meaning, not POS, so a same-POS pair such as
    ``sede`` (thirst, seat) is told apart by context. The target token may carry
    trailing punctuation or a pre-AO1990 diacritic (*pára*).
    *pos* forces a UDEP tag (``"ADP"``, ``"NOUN"``, ``"VERB"``, ``"ADJ"``) and the
    sense is resolved within it. *sense* forces a meaning slug of HOMOGRAPHS.
    *postag* goes to :func:`guess_sense` as the external-tagger hint; *sense*
    overrides it.

    Raises ValueError if the word is not a known homograph, or is a generated plural
    that the context reads as a verb form (:func:`guess_sense` gives None), and KeyError
    if *sense* has no IPA for the word.
    """
    raw = words[idx]
    token = _strip_edge(raw)
    word = _DIACRITIZED_TO_BASE.get(token, token)
    if word not in AMBIGUOUS_WORDS:
        raise ValueError(f"{raw!r} is not a known heterophonic homograph")

    if sense is None:
        sense = guess_sense(words, idx, pos=pos, postag=postag)
        if sense is None:
            raise ValueError(f"{raw!r} reads as a verb form here, and the table lists no verb sense of a plural")
    return HOMOGRAPHS[word][sense]


# ── diacritics lookup ─────────────────────────────────────────────────────────
# Non-canonical, non-AO1990 forms that force the correct vowel quality in a
# downstream rule-based G2P (convention: acute = open, circumflex = closed).
# Words with no meaningful diacritic change (ADP para/pelo, the demonstrative
# este) are omitted so add_extra_diacritics returns them unchanged.
_DIACRITIZED: dict = {
    ("acordo",     "agreement"):  "acôrdo",
    ("acordo",     "wake"):       "acórdo",
    ("acerto",     "settlement"): "acêrto",
    ("acerto",     "adjust"):     "acérto",
    ("cerro",      "hill"):       "cêrro",
    ("cerro",      "shut"):       "cérro",
    ("choro",      "weeping"):    "chôro",
    ("choro",      "weep"):       "chóro",
    ("colher",     "spoon"):      "colhér",   # noun = open ɛ
    ("colher",     "harvest"):    "colhêr",   # verb = closed e
    ("começo",     "beginning"):  "comêço",
    ("começo",     "begin"):      "coméço",
    ("conserto",   "repair"):     "consêrto",
    ("conserto",   "mend"):       "consérto",
    ("coro",       "choir"):      "côro",
    ("coro",       "blush"):      "córo",
    ("corte",      "court"):      "côrte",
    ("corte",      "cut"):        "córte",
    ("corte", "court_of_law"): "côrte",
    ("corte", "court_martial"): "côrte",
    ("forma",      "mould"):      "fôrma",
    ("forma",      "shape"):      "fórma",
    ("gosto",      "taste"):      "gôsto",
    ("gosto",      "like"):       "gósto",
    ("gozo",       "enjoyment"):  "gôzo",
    ("gozo",       "enjoy"):      "gózo",
    ("jogo",       "game"):       "jôgo",
    ("jogo",       "play"):       "jógo",
    ("molho",      "sauce"):      "môlho",
    ("molho",      "bundle"):     "mólho",
    ("molho", "soaking"): "môlho",
    ("olho",       "eye"):        "ôlho",
    ("olho",       "look"):       "ólho",
    ("para",       "stop"):       "pára",
    ("pelo",       "hair"):       "pêlo",
    ("pelo",       "peel"):       "pélo",
    ("peso",       "weight"):     "pêso",
    ("peso",       "weigh"):      "péso",
    ("peso", "burden"): "pêso",
    ("peso", "importance"): "pêso",
    ("peso", "currency"): "pêso",
    ("porto",      "harbour"):    "pôrto",
    ("porto",      "carry"):      "pórto",
    ("posto",      "station"):    "pôsto",
    ("posto",      "post"):       "pósto",
    ("posto",      "placed"):     "pôsto",
    ("rego",       "furrow"):     "rêgo",
    ("rego",       "water"):      "régo",
    ("rego", "crack"): "rêgo",
    ("seco",       "dry"):        "sêco",
    ("seco",       "dry_vb"):     "séco",
    ("sede",       "seat"):       "séde",     # seat (HQ) = open ɛ
    ("sede",       "thirst"):     "sêde",     # thirst    = closed e
    ("sede",       "be"):         "sêde",     # imperative of ser = closed e, as thirst
    ("sobre",      "sail"):       "sôbre",
    ("sobre",      "leftover"):   "sóbre",
    ("tola",       "head"):       "tóla",     # head/wood = open ɔ
    ("tola",       "foolish"):    "tôla",     # adj       = closed o
    ("torre",      "tower"):      "tôrre",
    ("torre",      "roast"):      "tórre",
    ("transtorno", "disorder"):   "transtôrno",
    ("transtorno", "upset"):      "transtórno",
    ("torno",      "lathe"):      "tôrno",
    ("torno",      "turn"):       "tórno",
    ("torno", "around"): "tôrno",
    ("troco",      "change"):     "trôco",
    ("troco",      "exchange"):   "tróco",
    ("toco",       "stump"):      "tôco",
    ("toco",       "play"):       "tóco",
    ("rogo",       "plea"):       "rôgo",
    ("rogo",       "beg"):        "rógo",
    ("choco",      "addled"):     "chôco",    # adj/noun = closed o
    ("choco",      "cuttlefish"): "chôco",
    ("choco",      "hatch"):      "chóco",    # verb     = open ɔ
    ("contorno",   "contour"):    "contôrno",
    ("contorno",   "circumvent"): "contórno",
    ("entorno",    "surroundings"): "entôrno",
    ("entorno",    "spill"):      "entórno",
    ("almoço",     "lunch"):      "almôço",
    ("almoço",     "dine"):       "almóço",
    # apoio has no entry: both senses are closed in Portugal, and the pt-BR verb
    # mark is in lect_sense_marks.csv. Every other sense that the roster lists
    # has an entry here, because the rules read a bare stressed e or o open
    # (tests/test_close_marks.py).
    ("rodo",       "turn"):       "ródo",
    ("rodo", "squeegee"): "rôdo",
    ("aposto",     "bet"):        "apósto",
    ("aposto", "apposition"): "apôsto",
    ("boto",       "put"):        "bóto",
    ("boto", "dolphin"): "bôto",
    ("esgoto",     "drain"):      "esgóto",
    ("esgoto", "sewer"): "esgôto",
    ("esposo",     "espouse"):    "espóso",
    ("interesse",  "concern"):    "interésse",
    ("interesse", "interest"): "interêsse",
    ("modelo",     "mould"):      "modélo",
    ("modelo", "model"): "modêlo",
    ("namoro",     "date"):       "namóro",
    ("nego",       "deny"):       "négo",
    ("nego", "guy"): "nêgo",
    ("bolo",       "devise"):     "bólo",
    ("cerca",      "enclose"):    "cérca",
    ("cerca", "fence"): "cêrca",
    ("tropeço",    "trip"):       "tropéço",
    ("tropeço", "stumble"): "tropêço",
    ("este",       "east"):       "éste",
    ("rolo",       "roll"):       "rôlo",
    ("rolo",       "tumble"):     "rólo",
    ("soco",       "punch"):      "sôco",
    ("soco",       "strike"):     "sóco",
    ("esforço",    "effort"):     "esfôrço",
    ("esforço",    "strive"):     "esfórço",
    ("conforto",   "comfort"):    "confôrto",
    ("conforto",   "soothe"):     "confórto",
    ("aborto",     "abortion"):   "abôrto",
    ("aborto",     "abort"):      "abórto",
    ("adorno",     "adornment"):  "adôrno",
    ("adorno",     "adorn"):      "adórno",
    ("reforço",    "reinforcement"): "refôrço",
    ("reforço",    "reinforce"):  "refórço",
    ("soldo",      "pay"):        "sôldo",
    ("soldo",      "weld"):       "sóldo",
    ("esboço",     "sketch"):     "esbôço",
    ("esboço",     "outline"):    "esbóço",
    ("governo",    "government"): "govêrno",
    ("governo",    "govern"):     "govérno",
    ("emprego",    "job"):        "emprêgo",
    ("emprego",    "employ"):     "emprégo",
    ("selo",       "stamp"):      "sêlo",
    ("selo",       "seal"):       "sélo",
    ("selo", "wax_seal"): "sêlo",
    ("selo", "seal_mark"): "sêlo",
    ("selo", "hallmark"): "sêlo",
    ("selo", "record_label"): "sêlo",
    ("gelo",       "ice"):        "gêlo",
    ("gelo",       "freeze"):     "gélo",
    ("zelo",       "zeal"):       "zêlo",
    ("zelo",       "tend"):       "zélo",
    ("cerco",      "siege"):      "cêrco",
    ("cerco",      "surround"):   "cérco",
    ("erro",       "error"):      "êrro",
    ("erro",       "err"):        "érro",
    ("sopro", "breath"): "sôpro",
    ("sopro", "blow"): "sópro",
    ("forro", "lining"): "fôrro",
    ("forro", "line"): "fórro",
    ("dobro", "double"): "dôbro",
    ("dobro", "fold"): "dóbro",
    ("abono", "allowance"): "abôno",
    ("abono", "vouch"): "abóno",
    ("logro", "deceit"): "lôgro",
    ("logro", "deceive"): "lógro",
    ("topo", "summit"): "tôpo",
    ("topo", "bump_into"): "tópo",
    ("jorro", "jet"): "jôrro",
    ("jorro", "gush"): "jórro",
    ("golfo", "gulf"): "gôlfo",
    ("golfo", "spew"): "gólfo",
    ("colmo", "culm"): "côlmo",
    ("colmo", "thatch"): "cólmo",
    ("fosso", "ditch"): "fôsso",
    ("fosso", "root_up"): "fósso",
    ("toldo", "awning"): "tôldo",
    ("toldo", "cloud_over"): "tóldo",
    ("arrojo", "boldness"): "arrôjo",
    ("arrojo", "hurl"): "arrójo",
    ("despojo", "spoils"): "despôjo",
    ("despojo", "strip"): "despójo",
    ("cobro", "cessation"): "côbro",
    ("cobro", "collect"): "cóbro",
    ("domo", "dome"): "dômo",
    ("domo", "tame"): "dómo",
    ("sobro", "cork_oak"): "sôbro",
    ("sobro", "be_left_over"): "sóbro",
    ("retorno", "return"): "retôrno",
    ("retorno", "go_back"): "retórno",
    ("desgosto", "sorrow"): "desgôsto",
    ("desgosto", "dislike"): "desgósto",
    ("desconforto", "discomfort"): "desconfôrto",
    ("desconforto", "discomfit"): "desconfórto",
    ("desdobro", "unfolding"): "desdôbro",
    ("desdobro", "unfold"): "desdóbro",
    ("redobro", "redoubling"): "redôbro",
    ("redobro", "redouble"): "redóbro",
    ("reboco", "plaster"): "rebôco",
    ("reboco", "tow"): "rebóco",
    ("decoro", "decorum"): "decôro",
    ("decoro", "memorize"): "decóro",
    ("decoro", "decorate"): "decóro",
    ("estofo", "stuffing"): "estôfo",
    ("estofo", "upholster"): "estófo",
    ("estofo", "mettle"): "estôfo",
    ("destroço", "wreckage"): "destrôço",
    ("destroço", "wreck"): "destróço",
    ("desafogo", "relief"): "desafôgo",
    ("desafogo", "relieve"): "desafógo",
    ("arroto", "belch"): "arrôto",
    ("arroto", "burp"): "arróto",
    ("consolo", "consolation"): "consôlo",
    ("consolo", "console"): "consólo",
    ("desconsolo", "disconsolation"): "desconsôlo",
    ("desconsolo", "dishearten"): "desconsólo",
    ("desacordo", "disagreement"): "desacôrdo",
    ("desacordo", "disagree"): "desacórdo",
    ("engodo", "bait"): "engôdo",
    ("engodo", "lure"): "engódo",
    ("escorço", "foreshortening"): "escôrço",
    ("escorço", "foreshorten"): "escórço",
    ("desaforo", "insolence"): "desafôro",
    ("desaforo", "affront"): "desafóro",
    ("abrolho", "caltrop"): "abrôlho",
    ("abrolho", "sprout"): "abrólho",
    ("rola", "turtledove"): "rôla",
    ("rola", "rolls"): "róla",
    ("solto", "loose"): "sôlto",
    ("solto", "release"): "sólto",
    ("encosto", "backrest"): "encôsto",
    ("encosto", "lean"): "encósto",
    ("apelo", "appeal"): "apêlo",
    ("apelo", "call_out"): "apélo",
    ("desprezo", "contempt"): "desprêzo",
    ("desprezo", "despise"): "desprézo",
    ("enredo", "plot"): "enrêdo",
    ("enredo", "entangle"): "enrédo",
    ("desenredo", "denouement"): "desenrêdo",
    ("desenredo", "disentangle"): "desenrédo",
    ("espeto", "skewer"): "espêto",
    ("espeto", "stab"): "espéto",
    ("aperto", "squeeze"): "apêrto",
    ("aperto", "tighten"): "apérto",
    ("desvelo", "devotion"): "desvêlo",
    ("desvelo", "unveil"): "desvélo",
    ("repelo", "hair_pull"): "repêlo",
    ("repelo", "pluck"): "repélo",
    ("arrepelo", "hair_pulling"): "arrepêlo",
    ("arrepelo", "snatch"): "arrepélo",
    ("congelo", "freezing"): "congêlo",
    ("congelo", "freeze"): "congélo",
    ("arremesso", "throw"): "arremêsso",
    ("arremesso", "fling"): "arremésso",
    ("arremedo", "imitation"): "arremêdo",
    ("arremedo", "mimic"): "arremédo",
    ("despego", "detachment"): "despêgo",
    ("despego", "detach"): "despégo",
    ("desapego", "indifference"): "desapêgo",
    ("desapego", "let_go"): "desapégo",
    ("apego", "attachment"): "apêgo",
    ("apego", "cling"): "apégo",
    ("desemprego", "noun"): "desemprêgo",
    ("desemprego", "verb"): "desemprégo",
    ("desmantelo", "dismantling"): "desmantêlo",
    ("desmantelo", "dismantle"): "desmantélo",
    ("atropelo", "trampling"): "atropêlo",
    ("atropelo", "run_over"): "atropélo",
    ("atropelo", "running_over"): "atropêlo",
    ("degelo", "thaw"): "degêlo",
    ("degelo", "thaw_out"): "degélo",
    ("desgelo", "defrosting"): "desgêlo",
    ("desgelo", "defrost"): "desgélo",
    ("desespero", "despair"): "desespêro",
    ("desespero", "despair_at"): "desespéro",
    ("escabelo", "stool"): "escabêlo",
    ("escabelo", "dishevel"): "escabélo",
    ("novelo", "yarn_ball"): "novêlo",
    ("novelo", "narrate"): "novélo",
    ("relevo", "relief_terrain"): "relêvo",
    ("relevo", "emphasize"): "relévo",
    ("aceno", "nod"): "acêno",
    ("aceno", "beckon"): "acéno",
    ("sopeso", "heft"): "sopêso",
    ("sopeso", "weigh_up"): "sopéso",
    ("empeno", "warping"): "empêno",
    ("empeno", "warp"): "empéno",
    ("desempeno", "straightening"): "desempêno",
    ("desempeno", "straighten"): "desempéno",
    ("sossego", "calm"): "sossêgo",
    ("sossego", "soothe"): "sosségo",
    ("desassossego", "disquiet"): "desassossêgo",
    ("desassossego", "disturb"): "desassosségo",
    ("esmero", "meticulousness"): "esmêro",
    ("esmero", "perfect"): "esméro",
    ("azedo", "sour"): "azêdo",
    ("azedo", "turn_sour"): "azédo",
    ("desempeço", "riddance"): "desempêço",
    ("desempeço", "free_up"): "desempéço",
    ("desemperro", "unjamming"): "desempêrro",
    ("desemperro", "unjam"): "desempérro",
    ("emperro", "jam"): "empêrro",
    ("emperro", "stick"): "empérro",
    ("tempero",    "seasoning"):  "tempêro",
    ("tempero",    "season"):     "tempéro",
    ("bola",       "ball"):       "bóla",     # ball       = open ɔ
    ("bola",       "loaf"):       "bôla",     # bôla bread = closed o
    ("cor",        "by_heart"):   "cór",      # "de cor"   = open ɔ
    ("cor",        "colour"):     "côr",      # colour     = closed o
    ("lobo",       "lobe"):       "lóbo",     # lobe       = open ɔ
    ("lobo",       "wolf"):       "lôbo",     # wolf       = closed o
    ("lobo", "sea_dog"): "lôbo",
    ("lobo", "fur_seal"): "lôbo",
    ("polo",       "pole"):       "pólo",     # pole/sport = open ɔ
    ("polo",       "fledgling"):  "pôlo",     # young bird = closed o
    ("renovo",     "renew"):      "renóvo",   # I renew    = open ɔ
    ("renovo",     "shoot"):      "renôvo",   # shoot/noun = closed o
    ("soma",       "add"):        "sóma",     # sums/verb  = open ɔ
    ("soma",       "sum"):        "sôma",     # sum/noun   = closed o
    ("força",      "force"):      "fórça",    # force/verb = open ɔ
    ("força",      "strength"):   "fôrça",    # strength   = closed o
    ("força", "by_force"): "fôrça",
    ("força", "encouragement"): "fôrça",
    ("força", "go_ahead"): "fôrça",
    ("fora",       "outside"):    "fóra",     # adverb     = open ɔ
    ("fora",       "had_been"):   "fôra",     # ser/ir     = closed o
    ("controlo", "control"): "contrôlo",
    ("controlo", "oversee"): "contrólo",
    ("reembolso", "refund"): "reembôlso",
    ("reembolso", "reimburse"): "reembólso",
    ("concerto", "concert"): "concêrto",
    ("concerto", "arrange"): "concérto",
    ("endereço", "address"): "enderêço",
    ("endereço", "direct"): "enderéço",
    ("segredo", "secret"): "segrêdo",
    ("segredo", "whisper"): "segrédo",
    ("confesso", "confess"): "confésso",
    ("confesso", "confessed"): "confêsso",
    ("demos", "gave"): "démos",
    ("demos", "give_subj"): "dêmos",
    ("pesa", "weighs"): "pésa",
    ("pesa", "weight"): "pêsa",
    ("pesas", "weighs"): "pésas",
    ("pesas", "weights"): "pêsas",
    ("olha", "looks"): "ólha",
    ("olha", "stew"): "ôlha",
    ("olhas", "looks"): "ólhas",
    ("olhas", "stews"): "ôlhas",
    ("solta", "lets_go"): "sólta",
    ("solta", "tether"): "sôlta",
    ("solta", "loose"): "sôlta",
    ("soltas", "lets_go"): "sóltas",
    ("soltas", "tethers"): "sôltas",
    ("soltas", "loose"): "sôltas",
    ("logo", "soon"): "lógo",
    ("logo", "logotype"): "lógo",
    ("meta", "goal"): "méta",
    ("meta", "put_subj"): "mêta",
    ("percebe", "perceive"): "percébe",
    ("percebe", "barnacle"): "percêbe",
}


# The plural of a generated plural row is written with the mark of its singular and an s.
_DIACRITIZED.update({(plural, sense): _DIACRITIZED[(PLURAL_OF[plural], sense)] + "s"
                     for plural, senses in HOMOGRAPHS.items() if plural in PLURAL_OF
                     for sense in senses if (PLURAL_OF[plural], sense) in _DIACRITIZED})


_MARKED_FORMS: frozenset[tuple[str, str]] = frozenset(
    (word, form) for (word, _sense), form in _DIACRITIZED.items()
)


def marked_forms() -> frozenset[tuple[str, str]]:
    """Return the ``(bare word, marked form)`` pairs of the homograph table.

    Each pair names a heterophonic homograph and one spelling that marks
    its reading with a diacritic, e.g. ``("sede", "séde")`` and
    ``("sede", "sêde")``. Senses that share a mark yield one pair, so a
    word can appear more than once but never with the same marked form.
    Only homograph marks are included, not the context-free marks that
    :func:`add_extra_diacritics` also writes.
    """
    return _MARKED_FORMS


# Diacritized form → base word, and → its senses (one form can serve several:
# "chôco" is addled or cuttlefish). They read pre-AO1990 and marked input.
_DIACRITIZED_TO_BASE:  dict = {v: k[0] for k, v in _DIACRITIZED.items()}
_DIACRITIZED_TO_SENSES: dict = {
    form: [s for (_, s), f in _DIACRITIZED.items() if f == form]
    for form in _DIACRITIZED.values()
}


_DEFAULT_ENGINE = "rules"
_UPOS_NORM = {"PROPN": "NOUN", "AUX": "VERB"}
# Senses that a hand-written resolver gives only on a frame; sense_evidence does not list them.
_FRAME_SENSES = frozenset({("sede", "be"), ("molho", "bundle"), ("demos", "give_subj")})


def _sure() -> bool:
    return True


def _unsure() -> bool:
    return False


def _plural_sense(words: list, idx: int, base: str, pos: str, proper: bool, postag: str) -> tuple:
    """Return (sense, sure) of the generated plural *base* at *idx*, as :func:`_guess_sense` does.
    The sense can be None.

    A second-person frame makes the form the verb of its singular (None when the singular has no
    verb sense that the form shares). Otherwise the singular rules read a copy of the sentence
    where the plural is singular. Their sense counts only when a rule or cue chose it; with no
    evidence the plural takes its PLURAL_DEFAULT, or None when it has none. A verb-only sense
    counts as no evidence outside the second-person frame.
    """
    if second_person(words, idx):
        return PLURAL_VERB.get(base), _sure
    singular = PLURAL_OF[base]
    if base == "cortes":
        gender = governing_gender(words, idx)
        if gender == "m":
            return "cut", _sure
        if gender == "f" or court_cue(words, idx):
            return "court", _sure
    if base == "metas" and meta_verb_frame(words, idx):
        return PLURAL_VERB[base], _sure
    if base == "percebes" and idx and _strip_edge(words[idx - 1]).lower() in _PERCEBE_TRADE_VERBS:
        return "barnacle", _sure
    if base == "formas":
        if mould_plural_cue(words, idx):
            return "mould", _sure
        if mould_purpose_verb(words, idx):
            return PLURAL_DEFAULT.get(base), _unsure
    copy = singular_context(words, idx, singular)
    sense, sure = _guess_sense(copy, idx, pos, proper, postag)
    if (base, sense) in PLURAL_VERB_ONLY or sense not in HOMOGRAPHS[base]:
        return PLURAL_DEFAULT.get(base), _unsure
    if pos is not None or postag is not None:
        return sense, sure
    if _rule_evidence(copy, idx, singular, proper):
        return sense, sure
    return PLURAL_DEFAULT.get(base), _unsure


def _rule_evidence(copy: list, idx: int, singular: str, proper: bool) -> bool:
    """Return True when the model or a rule, not a fallback, chose the sense of *singular*."""
    model = SenseModel.load()
    bare = list(copy)
    bare[idx] = singular
    if not proper and model.has(singular) and model.route(singular) == "model" \
            and model.margin(singular, bare, idx) >= model.margin_tau(singular):
        return True
    tail = copy[idx][len(singular):]
    pos, pos_evidence = pos_with_evidence(bare, idx, proper=proper, tail=tail)
    return sense_evidence(singular, copy, idx, pos, pos_evidence)


def guess_sense(words: list, idx: int, pos: str = None, proper: bool = False,
                postag: str = None) -> str | None:
    """Return the most likely meaning slug for the ambiguous word at *idx*, or
    None when the word is not a known homograph.

    A diacritized token (pre-AO1990, or output of :func:`add_extra_diacritics`)
    gives its sense directly (*séde* → seat, *pára* → stop); a form shared by
    several senses (*chôco*: addled, cuttlefish) only narrows the choice.
    *postag*, an external POS tag (e.g. from spaCy; ``PROPN`` reads as ``NOUN``,
    ``AUX`` as ``VERB``), decides only when that POS maps to exactly one sense of
    the word. *pos* forces a UDEP tag and the rule resolver. *proper* marks a
    mid-sentence capitalised token (:func:`proper_flags`): it biases the NOUN
    reading and skips the model. Otherwise the learned model decides when it
    routes the word to itself with enough margin, and the rules decide the rest.

    A generated plural (``data/plural_forms.csv``: *bolas*, *formas*, *cortes*) is read
    through its singular: the plural and the determiners before it are written singular,
    and the singular rules choose the sense. When that sense is a verb sense, which no
    plural row holds, the result is None.
    """
    return _guess_sense(words, idx, pos, proper, postag)[0]


def sense_is_sure(words: list, idx: int, proper: bool = False) -> bool:
    """Return True when a diacritic, a rule, a cue or the model chose the sense of the word at
    *idx*. Return False when :func:`guess_sense` gives a fallback: the default reading, a tie,
    or a choice that only a word-frequency prior makes. The default reading of "este" and a cue
    tie of "bola" still give True. A word that is not a homograph gives False.
    This says nothing about whether the sense is correct.
    """
    return _guess_sense(words, idx, None, proper, None)[1]()


def _rules_chose(base: str, words: list, normalised: list, idx: int, sense: str,
                 proper: bool, tail: str) -> bool:
    """Return True when a rule or cue chose *sense*, not a fallback."""
    if (base, sense) in _FRAME_SENSES:
        return True
    pos, evidence = pos_with_evidence(normalised, idx, proper=proper, tail=tail, priors=False)
    return _sense_chosen(base, words, idx, pos, evidence)


def _sense_chosen(base: str, words: list, idx: int, pos: str, pos_evidence: bool) -> bool:
    """:func:`sense_evidence`, except that senses of one POS with one pronunciation need only
    the evidence of the POS."""
    senses = POS_SENSES.get(base, {}).get(pos, [])
    if base not in _CUE_ONLY and len({HOMOGRAPHS[base][s] for s in senses}) == 1:
        return pos_evidence
    return sense_evidence(base, words, idx, pos, pos_evidence)


def _by_rules(base: str, words: list, normalised: list, idx: int, proper: bool = False,
              tail: str = "") -> tuple:
    """Return (sense, sure) of the rule scorer's POS for *base*."""
    sense = _resolve_sense(base, words, idx,
                           _scoring_guess_pos(normalised, idx, proper=proper, tail=tail))
    return sense, partial(_rules_chose, base, words, normalised, idx, sense, proper, tail)


def _guess_sense(words: list, idx: int, pos: str, proper: bool, postag: str) -> tuple:
    """Return (sense, sure) for :func:`guess_sense`. ``sure()`` is :func:`sense_is_sure`; it is
    a callable so that a caller who wants only the sense does not pay for it."""
    raw = words[idx]
    token = _strip_edge(raw)
    senses = _DIACRITIZED_TO_SENSES.get(token)
    if senses and len(senses) == 1:
        return senses[0], _sure
    base = _DIACRITIZED_TO_BASE.get(token, token)
    if base not in AMBIGUOUS_WORDS:
        return None, _unsure
    normalised = words
    if base != raw:
        normalised = list(words)
        normalised[idx] = base
    if senses:
        sense, sure = _guess_sense(normalised, idx, pos, proper, postag)
        return (sense, sure) if sense in senses else (senses[0], _unsure)
    if base in PLURAL_OF:
        return _plural_sense(words, idx, base, pos, proper, postag)
    if postag is not None:
        cands = POS_SENSES.get(base, {}).get(_UPOS_NORM.get(postag, postag))
        if cands and len(cands) == 1:
            return cands[0], _sure
    # The sense cues read the raw tokens: a comma on the target breaks a frame.
    if pos is not None:
        return _resolve_sense(base, words, idx, pos or _scoring_guess_pos(normalised, idx)), _sure
    # A clause-initial preposition never takes a comma: "Para, todos!", "gritou: Para, Rui!".
    tail = raw[len(raw.rstrip(".,;:!?")):]
    if tail == "," and base in ADP_IPA and (idx == 0 or words[idx - 1][-1:] in ".!?:"):
        return _by_rules(base, words, normalised, idx, tail=tail)
    # A first word, then a name between commas and a clause, is a verb with a
    # vocative ("Acordo, Rui, e saio."); "Porto, Portugal." is a place.
    vocative = idx == 0 and tail == "," and len(words) > 2 and words[1][-1:] == "," \
        and words[2][-1:] not in ".,;:!?"
    # A first word heading a list of nouns ("Almoço, jantar e ceia.") is a noun.
    if base in NOUNS_IPA and idx == 0 and _scoring_list_head(words):
        sense = _resolve_sense(base, words, idx, "NOUN")
        return sense, partial(_sense_chosen, base, words, idx, "NOUN", True)
    if proper and not vocative:
        return _by_rules(base, words, normalised, idx, proper=True)
    model = SenseModel.load()
    if (model.has(base) and model.route(base) == "model"
            and model.margin(base, normalised, idx) >= model.margin_tau(base)):
        return model.predict(base, normalised, idx), _sure
    return _by_rules(base, words, normalised, idx, tail=tail)


@cache
def _default_tagger():
    """Return a ``tugatagger.TugaTagger``, or None when the ``tagger`` extra is absent."""
    try:
        from tugatagger import TugaTagger
    except ImportError:
        return None
    return TugaTagger(engine=_DEFAULT_ENGINE)


def _postags(sentence: str, tagger) -> list:
    """Return one UPOS tag per ``\\w+`` word of *sentence*, in :func:`tokenize` order.

    *tagger* is any object whose ``tag(sentence)`` returns ``(token, UPOS)`` pairs.
    A word gets the tag of the tagger token that covers exactly its characters;
    a word that the tagger splits or merges gets None.
    """
    spans, cursor = {}, 0
    for token, upos in tagger.tag(sentence):
        start = sentence.find(token, cursor)
        if start >= 0:
            spans[(start, start + len(token))] = upos
            cursor = start + len(token)
    return [spans.get(m.span()) for m in _WORD.finditer(sentence)]


def _hinted_sense(words: list, idx: int, proper: bool, postags) -> str | None:
    """Return the sense of :func:`guess_sense`. When it is not sure, ``postags()[idx]`` is asked,
    and that tag decides if it names exactly one sense of the word."""
    sense, sure = _guess_sense(words, idx, None, proper, None)
    if sure():
        return sense
    base = _strip_edge(words[idx])
    tag = postags()[idx]
    cands = POS_SENSES.get(PLURAL_OF.get(base, base), {}).get(_UPOS_NORM.get(tag, tag), [])
    if len(cands) == 1 and cands[0] in HOMOGRAPHS[base] and (base, cands[0]) not in PLURAL_VERB_ONLY:
        return cands[0]
    return sense


def guess_pos(words: list, idx: int, proper: bool = False) -> str | None:
    """Return the lexical class (a UDEP tag) whose pronunciation the word at *idx*
    takes, or None when the word is not a known homograph.

    This is not a POS tagger: the class can differ from the syntactic slot. In
    "aquela tola comprou um carro" ``tola`` is a subject but keeps the adjective
    reading (foolish, closed ˈtolɐ), so the result is ``"ADJ"``. Use a real
    tagger (spaCy, Stanza) for syntax.
    A plain token gets the rule scorer's class (:func:`bifonia.scoring.guess_pos`),
    never the model's. A diacritized token (*pára*, *acôrdo*) gets the class of
    the sense :func:`guess_sense` reads off its diacritic, which context narrows
    for a shared form (*chôco*). *proper* biases the NOUN reading for a
    mid-sentence capitalised token.
    """
    raw = words[idx]
    token = _strip_edge(raw)
    base = _DIACRITIZED_TO_BASE.get(token, token)
    if base not in AMBIGUOUS_WORDS:
        return None
    if base in PLURAL_OF:
        sense = guess_sense(words, idx, proper=proper)
        if sense is not None:
            return SENSE_POS[base][sense]
        return guess_pos(singular_context(words, idx, PLURAL_OF[base]), idx, proper=proper)
    if token in _DIACRITIZED_TO_SENSES or base in _CUE_ONLY or base == "sede":
        return SENSE_POS[base][guess_sense(words, idx, proper=proper)]
    if base != raw:
        normalised = list(words)
        normalised[idx] = base
        return _scoring_guess_pos(normalised, idx, proper=proper)
    return _scoring_guess_pos(words, idx, proper=proper)


def proper_flags(text: str) -> list:
    """Return one bool per :func:`tokenize` token: True for a likely proper noun,
    a capitalised token inside a sentence ("Cerro Corá" is no finite verb).

    An all-caps word is never flagged inside a sentence, but after a first word
    in title case it still marks that first word as a name (an acronym, a roman
    numeral, an initial).
    A sentence ends at ``.``, ``!``, ``?`` or ``...``, also after a closing quote
    or bracket. A colon ends no sentence ("Governo: PS aprova orçamento." is a
    label), but the word after it takes the first-word rule, as in direct speech
    ("Ele disse: Jogo amanhã.")."""
    toks = _tokens(text)
    # The split turns "n.º" into "n." and "º"; read the pair as "nº".
    numero = [tok.lower() == "n." and nxt.strip(_EDGE_PUNCT) == "º"
              for tok, nxt in zip(toks, toks[1:] + [""])]
    ends = [tok[-1] in _SENTENCE_END for tok in toks]
    starts = [True] + [end or tok[-1] == ":" for tok, end in zip(toks, ends)]
    flags = [False] * len(toks)
    for i, tok in enumerate(toks):
        core = tok.lstrip("-")
        if not starts[i]:
            flags[i] = core[:1].isupper() and not core.isupper()
            continue
        # A first word is capitalised anyway, so it is flagged only when the next
        # token continues a name ("Cerro Corá", "Governo PS", "Choro IV") or is nº
        # ("Choro nº 13"); a bare number is no signal ("Choro 2 vezes"). An
        # all-caps next token counts only after a title-case first word. A first
        # word that ends its sentence ("Jogo. Depois.") and a lower-case word after
        # the first token ("Bem… jogo 3 vezes") start no name.
        if i + 1 == len(toks) or ends[i] or (i > 0 and not core[:1].isupper()):
            continue
        title_first = core[:1].isupper() and not core.isupper()
        nxt = "nº" if numero[i + 1] else toks[i + 1].lstrip("-").strip(_EDGE_PUNCT)
        flags[i] = bool((nxt[:1].isupper() and (title_first or not nxt.isupper()))
                        or nxt.lower() in {"nº", "nr"})
    return flags


_COMPOUND_PREFIXES = voc("compound_prefix_words")
_PERCEBE_TRADE_VERBS = voc("percebe_trade_verbs")
_ENCLITICS = voc("enclitics")


def _next_hyphen_is_compound(words: list, idx: int) -> bool:
    """Return True when a hyphenated word that is no enclitic follows: "meta-análise"."""
    nxt = words[idx + 1] if idx + 1 < len(words) else ""
    return nxt.startswith("-") and _strip_edge(nxt) not in _ENCLITICS


def add_extra_diacritics(sentence: str, lang: str = "pt-PT", *, context_free: bool = True,
                         tagger=None) -> str:
    """Return *sentence* with non-AO1990 diacritics on its heterophonic homographs.

    The marks make a rule-based G2P say the right vowel: acute (ó/é) is open
    /ɔ ɛ/, usually the verb; circumflex (ô/ê) is closed /o e/, usually the noun.
    A word that is not ambiguous, or whose reading needs no mark (ADP *para*,
    *pelo*), is unchanged. Each letter keeps its case (*Acórdo*, *ACÓRDO*).

    *lang* is the lect tag; ``None`` means the default. The marks follow European
    Portuguese for every lect without rows in ``data/lect_overrides.csv``.
    ``pt-BR``, ``pt-UY`` and their sub-lects have rows, because Brazilian
    Portuguese has a closed nasal stressed vowel in every sense of these words:
    *abono*, *aceno*, *domo*, *empeno* and *desempeno* stay unmarked, and *soma*
    is always *sôma*. This is an inference, not a sourced rule; the README gives
    the evidence.
    ``data/lect_sense_marks.csv`` holds marks of one sense of a word (*apóio*, the
    Brazilian verb).

    Words outside the homograph table take the context-free marks of
    ``data/context_free_marks.csv``: a mark an older spelling norm wrote and the
    lect says (*pêra* for pt-PT; *assembléia*, *heróico*, *lingüiça* for pt-BR).
    Each row names the pt-PT and pt-BR lect codes where orthography2ipa reads the
    mark better, and a tag takes the rows of its longest matching code. ``None``
    and ``pt`` mean ``pt-PT``; other lects get none of these marks.
    The table follows what orthography2ipa reads, so a caller with another G2P
    can pass ``context_free=False`` to write the homograph marks only.

    *tagger* helps only where :func:`sense_is_sure` is False: the sentence is then
    tagged, once, and the tag decides if it names one sense of the word. ``None``
    or ``False`` means no tagging. ``True`` uses the ``rules`` engine of tugatagger
    (``bifonia[tagger]``), and without that extra it means no tagging. Any
    object whose ``tag(sentence)`` returns ``(token, UPOS)`` pairs also works.
    docs/usage.md gives the measured effect.
    """
    overrides = lect_overrides(lang)
    sense_marks = lect_sense_marks(lang)
    marks = context_free_marks(lang) if context_free else {}
    words = tokenize(sentence)
    caps = proper_flags(sentence)
    if tagger is True:
        tagger = _default_tagger()
    postags = cache(lambda: _postags(sentence, tagger))
    replacements = {}
    for i, word in enumerate(words):
        base = _strip_edge(word)
        stem = PLURAL_OF.get(base, base)
        ending = base[len(stem):]
        if base not in AMBIGUOUS_WORDS:
            diacritized = marks.get(base)
        elif base in _COMPOUND_PREFIXES and _next_hyphen_is_compound(words, i):
            continue
        elif stem in overrides:
            diacritized = overrides[stem] and overrides[stem] + ending
        else:
            sense = _hinted_sense(words, i, caps[i], postags) if tagger else guess_sense(words, i, proper=caps[i])
            if (stem, sense) in sense_marks:
                diacritized = sense_marks[(stem, sense)] and sense_marks[(stem, sense)] + ending
            else:
                diacritized = _DIACRITIZED.get((base, sense))
        if diacritized:
            replacements[i] = diacritized
    if not replacements:
        return sentence

    # Walk the \w+ matches by position: str.replace would miss a capitalised token
    # and could hit a substring of another word.
    out, pos, idx = [], 0, 0
    for m in _WORD.finditer(sentence):
        out.append(sentence[pos:m.start()])
        tok = m.group(0)
        diac = replacements.get(idx)
        if diac is not None:
            diac = "".join(mark.upper() if letter.isupper() else mark
                           for letter, mark in zip(tok, diac))
        out.append(diac if diac is not None else tok)
        pos, idx = m.end(), idx + 1
    out.append(sentence[pos:])
    return "".join(out)
