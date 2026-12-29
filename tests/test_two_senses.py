"""One sentence with the same homograph twice: each occurrence takes the sense of its own context.

The expected senses come from the meaning of each sentence and from the roster
(`bifonia/data/heterophonic_homographs.csv`), the marks from the mark of each sense
(acute = open vowel, circumflex = close vowel). Each row is
(sentence, homograph, [(sense, mark), (sense, mark)]), the occurrences in order.
"""
import pytest

from bifonia import add_extra_diacritics, guess_sense, tokenize

LECTS = ["pt-PT", "pt-BR"]

DEFECTS = [
    ("Unte a forma antes de dar forma ao bolo.", "forma", [("mould", "fôrma"), ("shape", "fórma")]),
    ("Asse o bolo na forma redonda para ele ganhar forma.", "forma",
     [("mould", "fôrma"), ("shape", "fórma")]),
    ("Cheguei na sede da empresa com muita sede.", "sede", [("seat", "séde"), ("thirst", "sêde")]),
    ("Eu pelo as batatas enquanto o gato solta pelo.", "pelo", [("peel", "pélo"), ("hair", "pêlo")]),
]

CONTROLS = [
    ("Unte a forma antes de assar a massa.", "forma", [("mould", "fôrma")]),
    ("Comprei pão de forma.", "forma", [("mould", "fôrma")]),
    ("O queijo de forma alguma estava estragado.", "forma", [("shape", "fórma")]),
    ("O pão de forma mantém a forma depois de cortado.", "forma", [("mould", "fôrma"), ("shape", "fórma")]),
    ("Cheguei com sede à sede da empresa.", "sede", [("thirst", "sêde"), ("seat", "séde")]),
    ("O pelo do gato cai enquanto pelo as batatas.", "pelo", [("hair", "pêlo"), ("peel", "pélo")]),
]

REGRESSION = [
    ("A forma de bolo perdeu a forma.", "forma", [("mould", "fôrma"), ("shape", "fórma")]),
    ("Hoje posto o anúncio do posto de gasolina.", "posto", [("post", "pósto"), ("station", "pôsto")]),
    ("Amanhã conserto a geladeira, e o conserto sai barato.", "conserto",
     [("mend", "consérto"), ("repair", "consêrto")]),
    ("Já sei de cor a cor de cada fio.", "cor", [("by_heart", "cór"), ("colour", "côr")]),
    ("Gosto muito do gosto desse café.", "gosto", [("like", "gósto"), ("taste", "gôsto")]),
    ("Hoje almoço depois do almoço das crianças.", "almoço", [("dine", "almóço"), ("lunch", "almôço")]),
    ("Hoje jogo esse jogo de novo.", "jogo", [("play", "jógo"), ("game", "jôgo")]),
    ("Deixe a colher na pia e venha colher as laranjas.", "colher",
     [("spoon", "colhér"), ("harvest", "colhêr")]),
    ("Hoje começo o curso do começo.", "começo", [("begin", "coméço"), ("beginning", "comêço")]),
    ("Não acordo cedo, mas o acordo foi assinado.", "acordo",
     [("wake", "acórdo"), ("agreement", "acôrdo")]),
    ("Olho o mapa com um olho fechado.", "olho", [("look", "ólho"), ("eye", "ôlho")]),
    ("Vou colher as laranjas com uma colher na mão.", "colher",
     [("harvest", "colhêr"), ("spoon", "colhér")]),
]

OWN = [
    ("A forma do rosto mudou, mas guardei a forma de pão.", "forma",
     [("shape", "fórma"), ("mould", "fôrma")]),
    ("A sede do clube fica perto e eu estou com sede.", "sede", [("seat", "séde"), ("thirst", "sêde")]),
    ("O gosto do café é forte e eu gosto dele.", "gosto", [("taste", "gôsto"), ("like", "gósto")]),
    ("Ontem vi o jogo e eu jogo bola.", "jogo", [("game", "jôgo"), ("play", "jógo")]),
    ("Eu jogo bola e vi o jogo de ontem.", "jogo", [("play", "jógo"), ("game", "jôgo")]),
    ("O conserto do carro custou caro, mas amanhã conserto a janela.", "conserto",
     [("repair", "consêrto"), ("mend", "consérto")]),
    ("A cor da blusa é azul e sei de cor a tabuada.", "cor", [("colour", "côr"), ("by_heart", "cór")]),
    ("O almoço está pronto e eu almoço fora.", "almoço", [("lunch", "almôço"), ("dine", "almóço")]),
    ("O pelo do cão cai e eu pelo as cenouras.", "pelo", [("hair", "pêlo"), ("peel", "pélo")]),
]

REJECTED = [
    ("Asse a carne de forma lenta.", "forma", [("shape", "fórma")]),
    ("Unte de forma uniforme a assadeira.", "forma", [("shape", "fórma")]),
    ("Asse o frango de forma que fique dourado.", "forma", [("shape", "fórma")]),
    ("Unte bem, de forma generosa, a forma.", "forma", [("shape", "fórma"), ("mould", "fôrma")]),
    ("A forma redonda dá forma à massa no forno.", "forma", [("mould", "fôrma"), ("shape", "fórma")]),
    ("Ponha a forma no forno e dê forma à massa com a forma.", "forma",
     [("mould", "fôrma"), ("shape", "fórma"), ("mould", "fôrma")]),
    ("Dei forma à massa, unte a forma.", "forma", [("shape", "fórma"), ("mould", "fôrma")]),
    ('Ele disse "foi pelo".', "pelo", [("by_the", "pelo")]),
    ("Votou pelo sim, e não pelo.", "pelo", [("by_the", "pelo"), ("by_the", "pelo")]),
    ("O gato solta pelo.", "pelo", [("hair", "pêlo")]),
    ("Bebi água porque tinha sede e fui à sede da empresa, mas a sede continuava.", "sede",
     [("thirst", "sêde"), ("seat", "séde"), ("thirst", "sêde")]),
    ("Fui à sede da empresa com muita sede.", "sede", [("seat", "séde"), ("thirst", "sêde")]),
    ("Asse o bolo; a forma dele ficou perfeita.", "forma", [("shape", "fórma")]),
    ("Asse e coma; a forma do bolo é bonita.", "forma", [("shape", "fórma")]),
    ("Unte a forma; a forma física dele não importa.", "forma", [("mould", "fôrma"), ("shape", "fórma")]),
    ("Unte a forma. Depois a forma do bolo fica bonita.", "forma", [("mould", "fôrma"), ("shape", "fórma")]),
    ("Pré-aqueça o forno. Coloque a massa na forma.", "forma", [("mould", "fôrma")]),
    ("O forno está quente; ponha a forma lá dentro.", "forma", [("mould", "fôrma")]),
    ("O forno está quente. Ponha a forma lá dentro.", "forma", [("mould", "fôrma")]),
    ("Ponha no forno às 9.30 na forma grande.", "forma", [("mould", "fôrma")]),
    ("A avó deu forma antiaderente à neta.", "forma", [("mould", "fôrma")]),
    ("Ganhei forma de silicone no sorteio.", "forma", [("mould", "fôrma")]),
    ("Toma, forma de bolo para ti.", "forma", [("mould", "fôrma")]),
    ("Ele toma forma de bolo.", "forma", [("shape", "fórma")]),
    ("Dei forma de bolo ao barro.", "forma", [("shape", "fórma")]),
    ("Comprei pão de forma integral.", "forma", [("mould", "fôrma")]),
    ("Corte o pão de forma em fatias.", "forma", [("mould", "fôrma")]),
]

#: "pão de forma" reads as the loaf, so the manner reading after "pão" is lost.
KNOWN_LOSS = [
    ("Corte o pão de forma uniforme.", "forma", [("shape", "fórma")]),
]

PASSING = DEFECTS + REJECTED + CONTROLS + REGRESSION + OWN
ROWS = PASSING + [pytest.param(*row, marks=pytest.mark.xfail(strict=True, reason="pão de forma reads as the loaf"))
                  for row in KNOWN_LOSS]
IDS = [row[0] for row in PASSING + KNOWN_LOSS]


def _places(tokens, word):
    return [i for i, t in enumerate(tokens) if t.strip(".,;:!?").lower() == word]


@pytest.mark.parametrize("sentence, word, expected", ROWS, ids=IDS)
def test_each_occurrence_takes_its_own_sense(sentence, word, expected):
    tokens = tokenize(sentence)
    places = _places(tokens, word)
    assert [guess_sense(tokens, i) for i in places] == [sense for sense, _ in expected]


@pytest.mark.parametrize("lect", LECTS)
@pytest.mark.parametrize("sentence, word, expected", ROWS, ids=IDS)
def test_each_occurrence_gets_the_mark_of_its_sense(sentence, word, expected, lect):
    marked = tokenize(add_extra_diacritics(sentence, lect))
    places = _places(tokenize(sentence), word)
    assert [marked[i].strip(".,;:!?") for i in places] == [mark for _, mark in expected]


@pytest.mark.parametrize("lect", LECTS)
def test_defect_sentences_marked_in_full(lect):
    assert add_extra_diacritics(DEFECTS[0][0], lect) == "Unte a fôrma antes de dar fórma ao bolo."
    assert add_extra_diacritics(DEFECTS[2][0], lect) == "Cheguei na séde da empresa com muita sêde."
    assert add_extra_diacritics(DEFECTS[3][0], lect) == "Eu pélo as batatas enquanto o gato sólta pêlo."
