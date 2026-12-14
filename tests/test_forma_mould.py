"""«forma» right after "de"/"para" + a baked or moulded item is the mould.

Priberam (Papers: Languages/Portuguese/Orthography and Dictionaries/priberam_forma.html),
entry "forma ou fôrma 2 |ô|": "Molde sobre o qual ou dentro do qual se coloca
alguma substância fluida, que toma o feitio desse molde." The closed o is
written «fôrma». "forma de" + an abstract noun keeps the open-o shape/manner
reading «fórma».
"""
import pytest

from bifonia import add_extra_diacritics, tokenize


def _forma(sentence):
    out = [t.strip(".,;:!?") for t in tokenize(add_extra_diacritics(sentence, "pt-PT"))]
    return next(t for t in out if t in ("forma", "fôrma", "fórma"))


@pytest.mark.parametrize("sentence, expected", [
    ("Uma forma de bolo.", "fôrma"),
    ("Comprei uma forma de pão.", "fôrma"),
    ("Uma forma para bolos.", "fôrma"),
    ("Comprei uma forma de silicone.", "fôrma"),
    ("Partiu-se a forma de gelo.", "fôrma"),
    ("Qual é a forma de pagamento?", "fórma"),
    ("A forma do rosto.", "fórma"),
    ("De forma alguma.", "fórma"),
    ("Uma forma de arte.", "fórma"),
    ("Essa forma de governo caiu.", "fórma"),
    ("Uma pá em forma de pão.", "fórma"),
    ("A pedra tem forma de pão.", "fórma"),
    ("O queijo da Serra tem a forma de queijo tradicional.", "fórma"),
    ("A neve é uma forma de gelo.", "fórma"),
    ("Não há outra forma de pão.", "fórma"),
    ("A única forma de gelo que conheço.", "fórma"),
    ("Comprei a forma, de bolo não sei.", "fórma"),
])
def test_forma_mould_frame(sentence, expected):
    assert _forma(sentence) == expected
