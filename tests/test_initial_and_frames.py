"""Sentence-initial prepositions, all-caps input, and noun/verb frames.

Each mark comes from ``data/heterophonic_homographs.csv``: the ADP readings of
para, pelo and sobre take no mark; acordo wake is ɐˈkɔɾdu (acórdo); peso weight
is ˈpezu (pêso); jogo game is ˈʒoɡu (jôgo); almoço lunch is ɐɫˈmosu (almôço);
erro error is ˈeʁu (êrro).
"""
import pytest

from bifonia import add_extra_diacritics, guess_sense

_I219 = pytest.mark.xfail(strict=True, raises=AssertionError, reason="#219")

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
    # A preposition never stands before a comma (#219).
    pytest.param("Ele gritou: Para, Rui!", "Ele gritou: Pára, Rui!", marks=_I219),
    pytest.param("Olá. Para, Rui!", "Olá. Pára, Rui!", marks=_I219),
    pytest.param("Para, todos!", "Pára, todos!", marks=_I219),
    # A capitalised first word before a comma and a name is a name (#219).
    pytest.param("Porto, Lisboa, Faro.", "Pôrto, Lisboa, Faro.", marks=_I219),
    pytest.param("Porto, Portugal.", "Pôrto, Portugal.", marks=_I219),
    pytest.param("Corte, Madrid.", "Côrte, Madrid.", marks=_I219),
    ("PARA TODOS", "PARA TODOS"),
    ("PELO PAÍS", "PELO PAÍS"),
    # Frames.
    ("Quando acordo, tomo café.", "Quando acórdo, tomo café."),
    ("Ganhei peso este ano.", "Ganhei pêso este ano."),
    ("Que jogo jogas?", "Que jôgo jogas?"),
    ("Almoço, jantar e ceia.", "Almôço, jantar e ceia."),
    pytest.param("Quando acordo não há, há guerra.", "Quando acôrdo não há, há guerra.", marks=_I219),
    pytest.param("Pelo Sim Pelo Não", "Pelo Sim Pelo Não", marks=_I219),
    # Interrogative and exclamative "que" + a noun (#219).
    pytest.param("Que jogo vês?", "Que jôgo vês?", marks=_I219),
    pytest.param("Que almoço há hoje?", "Que almôço há hoje?", marks=_I219),
    pytest.param("Que jogo!", "Que jôgo!", marks=_I219),
    pytest.param("Que jogo, perguntas?", "Que jógo, perguntas?", marks=_I219),
    # A first noun of a list (#219).
    pytest.param("Almoço ou jantar?", "Almôço ou jantar?", marks=_I219),
    pytest.param("Acordo, tratado e lei.", "Acôrdo, tratado e lei.", marks=_I219),
    # A demonstrative subject before "para" + a determiner (#219).
    pytest.param("Isto para todos os relógios.", "Isto pára todos os relógios.", marks=_I219),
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
