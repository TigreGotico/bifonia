"""Probe set for three frame rules: "para todos", interrogative "que" + noun,
and a list-initial noun.

The probes are hand-written sentences, not a benchmark. Each expected mark
comes from the meaning of the sentence and the roster rows in
``data/heterophonic_homographs.csv``. "fire" probes need the rule; "near" probes
have a similar shape where the rule must not change the reading.
"""
import pytest

from bifonia import add_extra_diacritics, guess_sense
from bifonia.scoring import list_head

PARA_TODOS = [
    # fire: para is the preposition
    ("Para todos os gostos.", "Para todos os gostos."),
    ("PARA TODOS", "PARA TODOS"),
    ("Para todas as idades.", "Para todas as idades."),
    ("Para todos verem, levanta-te.", "Para todos verem, levanta-te."),
    ("Há lugar para todos.", "Há lugar para todos."),
    ("Para todas as ocasiões, um vestido.", "Para todas as ocasiões, um vestido."),
    ("Um bom dia para todos!", "Um bom dia para todos!"),
    ("Para todos, um abraço.", "Para todos, um abraço."),
    # near: para is the verb
    ("Para tudo!", "Pára tudo!"),
    ("Pára todos os dias às cinco.", "Pára todos os dias às cinco."),
    ("O autocarro para todos os dias às cinco.", "O autocarro pára todos os dias às cinco."),
    ("Para, Rui!", "Pára, Rui!"),
    ("O comboio para aqui.", "O combóio pára aqui."),
    ("Isso não para.", "Isso não pára."),
    ("A máquina para de repente.", "A máquina pára de repente."),
    ("O porteiro para todos os visitantes.", "O porteiro pára todos os visitantes."),
]

QUE_NOUN = [
    # fire: a noun between interrogative que and a finite verb
    ("Que jogo jogas?", "Que jôgo jogas?"),
    ("Que acordo assinaram?", "Que acôrdo assinaram?"),
    ("Que peso tens?", "Que pêso tens?"),
    ("Que erro cometeste?", "Que êrro cometeste?"),
    ("Que governo temos?", "Que govêrno temos?"),
    ("Que jogo jogaste ontem?", "Que jôgo jogaste ontem?"),
    ("Que almoço queres?", "Que almôço queres?"),
    ("Que gosto tem?", "Que gôsto tem?"),
    # near: the word is the 1sg verb
    ("O que jogo eu?", "O que jógo eu?"),
    ("Sei que acordo cedo.", "Sei que acórdo cedo."),
    ("Que jogo eu agora?", "Que jógo eu agora?"),
    ("Disse que jogo amanhã.", "Disse que jógo amanhã."),
    ("Acho que erro muito.", "Acho que érro muito."),
    ("Ele diz que olho mal.", "Ele diz que ólho mal."),
    ("Sabes que almoço cedo?", "Sabes que almóço cedo?"),
]

LIST_HEAD = [
    # fire: the first item of a list of nouns
    ("Almoço, jantar e ceia.", "Almôço, jantar e ceia."),
    ("Almoço, lanche e jantar.", "Almôço, lanche e jantar."),
    ("Jogo, set e partida.", "Jôgo, set e partida."),
    ("Peso, altura e idade.", "Pêso, altura e idade."),
    ("Governo, oposição e sindicatos.", "Govêrno, oposição e sindicatos."),
    ("Acordo, aliança e lei.", "Acôrdo, aliança e lei."),
    ("Erro, falha ou omissão.", "Êrro, falha ou omissão."),
    ("Gosto, textura e cor.", "Gôsto, textura e côr."),
    # near: the first word is a 1sg verb
    ("Almoço, janto e ceio.", "Almóço, janto e ceio."),
    ("Almoço, depois saio.", "Almóço, depois saio."),
    ("Acordo, Rui, e saio.", "Acórdo, Rui, e saio."),
    ("Olho, Ana, e não vejo.", "Ólho, Ana, e não vejo."),
    ("Jogo, corro e nado.", "Jógo, corro e nado."),
    ("Acordo, levanto-me e saio.", "Acórdo, levanto-me e saio."),
    ("Almoço, durmo e saio.", "Almóço, durmo e saio."),
]


@pytest.mark.parametrize("sentence,expected", PARA_TODOS + QUE_NOUN + LIST_HEAD)
def test_probe(sentence, expected):
    assert add_extra_diacritics(sentence) == expected


@pytest.mark.parametrize("words,idx,expected", [
    (["que", "jogo", ""], 1, "play"),
    (["que", "jogo"], 1, "play"),
    (["para", "todos"], 0, "purpose"),
    (["para", ""], 0, "stop"),
    (["almoço,", "", "e"], 0, "dine"),
    (["almoço,"], 0, "lunch"),
])
def test_edge_tokens(words, idx, expected):
    assert guess_sense(words, idx) == expected


def test_list_head_edges():
    assert not list_head([])
    assert not list_head(["almoço,"])
    assert not list_head(["almoço,", ""])
    assert not list_head(["almoço,", "jantar", ""])
    assert list_head(["almoço,", "jantar", "e", "ceia."])
