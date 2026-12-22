"""Read a generated plural through its singular.

The rules of :mod:`bifonia.scoring` and :mod:`bifonia.senses` key on the singular spelling
of a homograph and on singular determiners (*a*, *uma*, *da*, *esta*). A plural is read in
a copy of the sentence where the plural is its singular and the one or two tokens before
it, when they are determiners, are singular too. No rule needs a plural twin.
"""

from bifonia.vocab import voc

SINGULAR_DETERMINER = {
    "os": "o", "as": "a", "uns": "um", "umas": "uma",
    "dos": "do", "das": "da", "nos": "no", "nas": "na", "aos": "ao", "às": "à",
    "pelos": "pelo", "pelas": "pela", "dumas": "duma", "duns": "dum", "numas": "numa", "nuns": "num",
    "estes": "este", "estas": "esta", "esses": "esse", "essas": "essa",
    "aqueles": "aquele", "aquelas": "aquela", "meus": "meu", "minhas": "minha",
    "teus": "teu", "tuas": "tua", "seus": "seu", "suas": "sua",
    "nossos": "nosso", "nossas": "nossa", "outros": "outro", "outras": "outra",
}
_REACH = 2


def singular_context(words: list, idx: int, singular: str) -> list:
    """Return a copy of *words* with the plural at *idx* written as *singular*, keeping its
    trailing punctuation, and the determiners among the :data:`_REACH` tokens before it singular."""
    out = list(words)
    out[idx] = singular + words[idx][len(singular) + 1:]
    for j in range(max(0, idx - _REACH), idx):
        out[j] = SINGULAR_DETERMINER.get(words[j], words[j])
    return out


# Fillers that can stand between "tu" and a second-person verb: "tu não cortes", "tu te interesses".
_OBJECT_ARTICLES = frozenset({"o", "a", "os", "as", "um", "uma", "uns", "umas"})
_PRENOMINAL = frozenset(voc("prenominal_adjectives"))
_INFINITIVE_END = ("ar", "er", "ir", "or")
_FILLERS = frozenset({"não", "já", "também", "nunca", "sempre", "ainda", "te"})


def second_person(words: list, idx: int) -> bool:
    """Return True when the token at *idx* is in a second-person frame: "tu" before it with
    only fillers between ("tu não cortes", "tu te interesses"), "te" right before it, "se" or "que" right before it and an article after it ("se forças o motor"), or "não"
    right before it at the start of a sentence or after "que" ("Não cortes o pão", "que não cortes").
    A "não" after a comma or inside a clause is no frame ("Tens problemas, não interesses")."""
    j = idx - 1
    if j >= 0 and words[j] == "te":
        return True
    if j >= 0 and words[j] in ("se", "que") and idx + 1 < len(words) and words[idx + 1] in _OBJECT_ARTICLES:
        return not (words[idx + 1] == "a" and idx + 2 < len(words) and words[idx + 2].endswith(_INFINITIVE_END))
    if j >= 0 and words[j] == "não" and (j == 0 or words[j - 1] == "que" or words[j - 1][-1] in ".!?"):
        return True
    while j >= 0 and words[j] in _FILLERS:
        j -= 1
    return j >= 0 and words[j] == "tu"


_MASCULINE = frozenset(
    "os uns dos nos aos pelos destes desses daqueles estes esses aqueles meus teus seus nossos "
    "outros dois muitos poucos vários alguns todos duns nuns".split())
_FEMININE = frozenset(
    "as umas das nas às pelas destas dessas daquelas estas essas aquelas minhas tuas suas nossas "
    "outras duas muitas poucas várias algumas todas dumas numas".split())


def governing_gender(words: list, idx: int) -> str | None:
    """Return "m" or "f" when a plural determiner governs the token at *idx*, or None.

    The determiner is the token right before *idx* ("as cortes"), or two tokens before it with
    a word of `prenominal_adjectives.voc` between ("as antigas cortes", "os grandes cortes").
    A noun between them ("para as pessoas cortes") gives no gender.
    """
    prev = words[idx - 1] if idx else ""
    if prev not in _MASCULINE and prev not in _FEMININE and idx > 1 and prev in _PRENOMINAL:
        prev = words[idx - 2]
    return "m" if prev in _MASCULINE else "f" if prev in _FEMININE else None
