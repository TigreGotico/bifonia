"""A word that opens a sentence or a list item as a noun, "sobre ambas", and "tenho sede de".

Each row holds the pt-BR text. Rows with the same text on origin/dev are controls (a verb that
stays a verb, a noun that stays a noun); the other rows fail on origin/dev.
"""
import pytest

from bifonia import add_extra_diacritics

ROWS = [
    ('Em seguida, fique de pé sobre ambas as pernas.',
     'Em seguida, fique de pé sobre ambas as pernas.'),  # fails on origin/dev
    ('Fique de pé sobre a mesa.',
     'Fique de pé sobre a mesa.'),  # control
    ('Tem jogo com detector de mentiras, jogo para cuidar de um panda-gigante e jogo para juntar azulejos portugueses.',
     'Tem jôgo com detector de mentiras, jôgo para cuidar de um panda-gigante e jôgo para juntar azulejos portugueses.'),  # fails on origin/dev
    ('Jogo do Flamengo com estádio preto e branco não dá, não pode!',
     'Jôgo do Flamengo com estádio preto e branco não dá, não pode!'),  # fails on origin/dev
    ('Conforto e mais praticidade nas atividades do seu dia a dia!',
     'Confôrto e mais praticidade nas atividades do seu dia a dia!'),  # fails on origin/dev
    ('Jogo do Brasil hoje.',
     'Jôgo do Brasil hoje.'),  # fails on origin/dev
    ('Gosto e qualidade em cada detalhe!',
     'Gôsto e qualidade em cada detalhe!'),  # fails on origin/dev
    ('Tem bolo, jogo para as crianças e música.',
     'Tem bolo, jôgo para as crianças e música.'),  # fails on origin/dev
    ('Reforço do policiamento nas ruas.',
     'Refôrço do policiamento nas ruas.'),  # fails on origin/dev
    ('Começo de ano com descontos!',
     'Comêço de ano com descontos!'),  # control
    ('Gosto do Flamengo.',
     'Gósto do Flamengo.'),  # control
    ('Gosto de você.',
     'Gósto de você.'),  # control
    ('Troco do pão sobrou na caixa.',
     'Tróco do pão sobrou na caixa.'),  # control
    ('Apelo da sentença ao tribunal superior.',
     'Apélo da sentença ao tribunal superior.'),  # control
    ('Arroto da beleza desta paisagem.',
     'Arróto da beleza desta paisagem.'),  # control
    ('Jogo e ganho sempre.',
     'Jógo e ganho sempre.'),  # control
    ('Gosto e recomendo.',
     'Gôsto e recomendo.'),  # control
    ('Acordo e tomo café.',
     'Acórdo e tomo café.'),  # control
    ('Zelo e cuido da casa.',
     'Zélo e cuido da casa.'),  # control
    ('Arroto e engulo de volta por pudor.',
     'Arróto e engulo de volta por pudor.'),  # control
    ('Apoio e carinho da família.',
     'Apoio e carinho da família.'),  # control
    ('Chego cedo, jogo para ganhar e volto.',
     'Chego cedo, jógo para ganhar e volto.'),  # control
    ('Se há festa, topo na hora e apareço.',
     'Se há festa, tópo na hora e apareço.'),  # control
    ('A sede da empresa fica na Av. Paulista, e eu tenho sede de vencer!',
     'A séde da empresa fica na Av. Paulista, e eu tenho sêde de vencer!'),  # fails on origin/dev
    ('Tenho sede de vencer no jogo.',
     'Tenho sêde de vencer no jôgo.'),  # fails on origin/dev
    ('Temos sede de mudança.',
     'Temos sêde de mudança.'),  # fails on origin/dev
    ('A empresa tem sede em Lisboa.',
     'A empresa tem séde em Lisboa.'),  # control
    ('A empresa tem sede social em Braga.',
     'A empresa tem séde social em Braga.'),  # control
    ('A organização tem sede de operações em Paris.',
     'A organização tem séde de operações em Paris.'),  # control
    ('A multinacional tem sede na Alemanha.',
     'A multinacional tem séde na Alemanha.'),  # control
    ('A sede da empresa fica em Lisboa.',
     'A séde da empresa fica em Lisboa.'),  # control
]


@pytest.mark.parametrize("sentence,expected", ROWS)
def test_reading(sentence, expected):
    assert add_extra_diacritics(sentence, "pt-BR") == expected
