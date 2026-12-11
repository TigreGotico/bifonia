"""Read a generated plural through its singular.

The rules of :mod:`bifonia.scoring` and :mod:`bifonia.senses` key on the singular spelling
of a homograph and on singular determiners (*a*, *uma*, *da*, *esta*). A plural is read in
a copy of the sentence where the plural is its singular and the one or two tokens before
it, when they are determiners, are singular too. No rule needs a plural twin.
"""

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
_FILLERS = frozenset({"não", "já", "também", "nunca", "sempre", "ainda", "te"})


def second_person(words: list, idx: int) -> bool:
    """Return True when the token at *idx* is in a second-person frame: "tu" before it with
    only fillers between, or "te" or "não" right before it ("não te interesses", "não cortes")."""
    j = idx - 1
    if j >= 0 and words[j] in ("te", "não"):
        return True
    while j >= 0 and words[j] in _FILLERS:
        j -= 1
    return j >= 0 and words[j] == "tu"
