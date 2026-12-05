"""Sentence-initial prepositions, all-caps input, and noun/verb frames.

Each mark comes from ``data/heterophonic_homographs.csv``: the ADP readings of
para, pelo and sobre take no mark; acordo wake is ɐˈkɔɾdu (acórdo); peso weight
is ˈpezu (pêso); jogo game is ˈʒoɡu (jôgo); almoço lunch is ɐɫˈmosu (almôço);
erro error is ˈeʁu (êrro).
"""
import pytest

from bifonia import add_extra_diacritics, guess_sense

ROWS = [
    # A first word with a preposition reading before a name stays the preposition.
    ("Pelo Pedro soube da notícia.", "Pelo Pedro soube da notícia."),
    ("Sobre Lisboa não sei nada.", "Sobre Lisboa não sei nada."),
    ("Para Maria é fácil.", "Para Maria é fácil."),
    ("Pelo caminho encontrei o João.", "Pelo caminho encontrei o João."),
    ("Pelo menos tentou.", "Pelo menos tentou."),
    # A first word followed by a comma is an imperative with a vocative: the verb.
    ("Para, Rui!", "Pára, Rui!"),
    ("Para, Ana.", "Pára, Ana."),
    ("Para, Pedro, chega!", "Pára, Pedro, chega!"),
    ("Para, João, estás a magoar-me.", "Pára, João, estás a magoar-me."),
    ("Para, por favor.", "Pára, por favor."),
    ("Pára, Maria!", "Pára, Maria!"),
    ("Para o Pedro foi fácil.", "Para o Pedro foi fácil."),
    ("Acordo, Rui, e saio.", "Acórdo, Rui, e saio."),
    ("Olho, Ana, e não vejo.", "Ólho, Ana, e não vejo."),
    # A proper-flagged homograph that is not a first word keeps the name reading.
    ("Instalação, Conserto, Manutenção e Limpeza de Coifas.", "Instalação, Consêrto, Manutenção e Limpeza de Coifas."),
    ("A Suprema Corte, liderada pelo juiz, decidiu.", "A Suprema Côrte, liderada pelo juiz, decidiu."),
    ("Visitei Lisboa, Porto, Braga e Faro.", "Visitei Lisboa, Pôrto, Braga e Faro."),
    ("Então, Governo, que fazem?", "Então, Govêrno, que fazem?"),
    ("Sim, Coro, cantem.", "Sim, Côro, cantem."),
    ("Obrigado, Porto, por tudo.", "Obrigado, Pôrto, por tudo."),
    # A first word followed by a list, not by one name, keeps the name reading.
    ("Porto, Lisboa e Faro.", "Pôrto, Lisboa e Faro."),
    ("Torre, Ana e Rui.", "Tôrre, Ana e Rui."),
    pytest.param("Ele gritou: Para, Rui!", "Ele gritou: Pára, Rui!", marks=pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="#219: a vocative after a colon reads as the preposition")),
    pytest.param("Porto, Lisboa, Faro.", "Pôrto, Lisboa, Faro.", marks=pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="#219: a first word before a comma and a list reads as the verb")),
    pytest.param("PARA TODOS", "PARA TODOS", marks=pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="#214: sentence-initial para before todos reads as the verb")),
    ("PELO PAÍS", "PELO PAÍS"),
    # Frames.
    ("Quando acordo, tomo café.", "Quando acórdo, tomo café."),
    ("Ganhei peso este ano.", "Ganhei pêso este ano."),
    pytest.param("Que jogo jogas?", "Que jôgo jogas?", marks=pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="#216: a noun after interrogative que reads as the verb")),
    pytest.param("Almoço, jantar e ceia.", "Almôço, jantar e ceia.", marks=pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="#217: a list-initial noun reads as the verb")),
    pytest.param("Quando acordo não há, há guerra.", "Quando acôrdo não há, há guerra.", marks=pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="#219: the noun acordo after quando reads as the verb")),
    pytest.param("Pelo Sim Pelo Não", "Pelo Sim Pelo Não", marks=pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="#219: the second Pelo of a name-like pair gets the Pêlo mark")),
    # One token: the roster default reading.
    ("peso", "pêso"),
    ("erro", "êrro"),
]


@pytest.mark.parametrize("sentence,expected", ROWS)
def test_marks(sentence, expected):
    assert add_extra_diacritics(sentence) == expected


@pytest.mark.parametrize("words,expected", [
    (["para,", ""], "stop"),
    (["jogo,", ""], "play"),
])
def test_empty_second_token(words, expected):
    assert guess_sense(words, 0) == expected
