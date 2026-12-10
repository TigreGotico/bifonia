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
    ('Almoço do que sobrou ontem.',
     'Almóço do que sobrou ontem.'),  # control
    ('Jogo e ganho sempre.',
     'Jógo e ganho sempre.'),  # control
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

# A verb reading that the rules do not reach. The first row reads the same on origin/dev; the
# others read as the verb there.
KNOWN_MISSES = [
    ('Gosto e recomendo.', 'Gósto e recomendo.',
     'a sentence-initial "gosto" before "e" and a verb reads as the noun'),
    ('Jogo da varanda as chaves para ele.', 'Jógo da varanda as chaves para ele.',
     'a word of initial_nouns.voc before da/do is the noun, also when a direct object follows'),
    ('Reforço da minha parte o pedido.', 'Refórço da minha parte o pedido.',
     'a word of initial_nouns.voc before da/do is the noun, also when a direct object follows'),
    ('Erro do começo ao fim quando tento.', 'Érro do comêço ao fim quando tento.',
     'a word of initial_nouns.voc before da/do is the noun, also in "do começo ao fim"'),
]

@pytest.mark.parametrize("sentence,expected", ROWS + [
    pytest.param(sentence, expected, marks=pytest.mark.xfail(strict=True, reason=reason))
    for sentence, expected, reason in KNOWN_MISSES])
def test_reading(sentence, expected):
    assert add_extra_diacritics(sentence, "pt-BR") == expected
