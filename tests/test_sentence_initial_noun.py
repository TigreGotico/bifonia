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
    ('Reforço do policiamento nas ruas.',
     'Refôrço do policiamento nas ruas.'),  # fails on origin/dev
    ('Começo de ano com descontos!',
     'Comêço de ano com descontos!'),  # control
    ('Gosto do Flamengo.',
     'Gósto do Flamengo.'),  # control
    ('Gosto de você.',
     'Gósto de você.'),  # control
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
    ('Tem dias que acordo cedo, jogo com os amigos e volto.',
     'Tem dias que acórdo cedo, jógo com os amigos e volto.'),  # control
    ('Há quem diga que erro, peso para cada lado e sigo.',
     'Há quem diga que érro, péso para cada lado e sigo.'),  # control
    ('Tem gente que acorda, jogo para ver e dorme.',
     'Tem gente que acorda, jógo para ver e dorme.'),  # control
    ('Tem vezes que erro, erro de novo e sigo.',
     'Tem vezes que érro, érro de novo e sigo.'),  # control
    ('Há momentos em que peso, peso para mais e emagreço.',
     'Há momentos em que péso, péso para mais e emagreço.'),  # control
    ('O jogo começa e eu jogo para ganhar, jogo com raça.',
     'O jôgo começa e eu jógo para ganhar, jógo com raça.'),  # control
    ('O peso é grande e eu peso com cuidado, peso para não errar.',
     'O pêso é grande e eu péso com cuidado, péso para não errar.'),  # control
    ('O jogo acabou, jogo para casa as chaves.',
     'O jôgo acabou, jógo para casa as chaves.'),  # control
    ('O site tem jogo com dados, jogo para crianças e jogo de cartas.',
     'O site tem jôgo com dados, jôgo para crianças e jôgo de cartas.'),  # fails on origin/dev
    ('Tem jogo de cartas, jogo com eles e depois saio.',
     'Tem jôgo de cartas, jógo com eles e depois saio.'),  # control
    ('Tem jogo de cartas, jogo com eles e ela ganha.',
     'Tem jôgo de cartas, jógo com eles e ela ganha.'),  # control
    ('Tem jogo de cartas, jogo com eles e não perco.',
     'Tem jôgo de cartas, jógo com eles e não perco.'),  # control
    ('Tem jogo de cartas, jogo com eles e a gente ri.',
     'Tem jôgo de cartas, jógo com eles e a gente ri.'),  # control
    ('Tem jogo de cartas, jogo com eles e saímos juntos.',
     'Tem jôgo de cartas, jógo com eles e saímos juntos.'),  # control
    ('Tem jogo de cartas, jogo com eles e às vezes ganho.',
     'Tem jôgo de cartas, jógo com eles e às vezes ganho.'),  # control
    ('Tem jogo de cartas, jogo com eles e quase sempre perco.',
     'Tem jôgo de cartas, jógo com eles e quase sempre perco.'),  # control
    ('Tem jogo de cartas, jogo com eles e o tempo passa.',
     'Tem jôgo de cartas, jógo com eles e o tempo passa.'),  # control
    ('Tem jogo de cartas, jogo com eles e com elas.',
     'Tem jôgo de cartas, jógo com eles e com elas.'),  # control
    ('Tem jogo de cartas, jogo com eles e também com elas.',
     'Tem jôgo de cartas, jógo com eles e também com elas.'),  # control
    ('Tem jogo de cartas, jogo com eles e eles comigo.',
     'Tem jôgo de cartas, jógo com eles e eles comigo.'),  # control
    ('Tem jogo de cartas, jogo com os amigos e os primos.',
     'Tem jôgo de cartas, jógo com os amigos e os primos.'),  # control
    ('Tem jogo de cartas, e jogo com eles.',
     'Tem jôgo de cartas, e jógo com eles.'),  # control
    ('Tem jogo de futebol, jogo para ganhar e sempre ganho.',
     'Tem jôgo de futebol, jógo para ganhar e sempre ganho.'),  # control
    ('Tem jogo de futebol, jogo com raça e muita garra.',
     'Tem jôgo de futebol, jógo com raça e muita garra.'),  # control
    ('Tem jogo de futebol, jogo com raça e coragem.',
     'Tem jôgo de futebol, jógo com raça e coragem.'),  # control
    ('Há jogo de futebol, jogo com raça e garra até o fim.',
     'Há jôgo de futebol, jógo com raça e garra até o fim.'),  # control
    ('Tem jogo de cartas, jogo de dados e jogo de tabuleiro.',
     'Tem jôgo de cartas, jôgo de dados e jôgo de tabuleiro.'),  # fails on origin/dev
    ('Tem erro de cálculo, erro de digitação e erro de grafia.',
     'Tem êrro de cálculo, êrro de digitação e êrro de grafia.'),  # fails on origin/dev
    ('Tem jogo hoje, jogo com meu time, jogo com raça.',
     'Tem jôgo hoje, jógo com meu time, jógo com raça.'),  # control
    ('Tem jogo hoje, jogo com raça, jogo para ganhar.',
     'Tem jôgo hoje, jógo com raça, jógo para ganhar.'),  # control
    ('Tem jogo de futebol, jogo para ganhar.',
     'Tem jôgo de futebol, jógo para ganhar.'),  # control
    ('Tem peso de academia, peso para pesca e peso de papel.',
     'Tem pêso de academia, pêso para pesca e pêso de papel.'),  # fails on origin/dev
    ('Tinha jogo de tabuleiro, jogo de cartas e jogo de dados.',
     'Tinha jôgo de tabuleiro, jôgo de cartas e jôgo de dados.'),  # fails on origin/dev
    ('Há anos, jogo com os mesmos amigos.',
     'Há anos, jógo com os mesmos amigos.'),  # control
    ('Há tempos, jogo para ganhar.',
     'Há tempos, jógo para ganhar.'),  # control
    ('Tem muito tempo, jogo com ele.',
     'Tem muito tempo, jógo com ele.'),  # control
    ('Existe um jeito, jogo com calma e venço.',
     'Existe um jeito, jógo com calma e venço.'),  # control
    ('Tem vezes, erro de novo e sigo.',
     'Tem vezes, érro de novo e sigo.'),  # control
    ('Tem dias, nós saímos e jogo com eles.',
     'Tem dias, nós saímos e jógo com eles.'),  # control
    ('Tem dias, a gente sai, jogo com eles e volta.',
     'Tem dias, a gente sai, jógo com eles e volta.'),  # control
    ('O jogo do Brasil acabou, jogo para casa as chaves.',
     'O jôgo do Brasil acabou, jógo para casa as chaves.'),  # control
    ('O jogo de futebol cansa, jogo para relaxar.',
     'O jôgo de futebol cansa, jógo para relaxar.'),  # control
    ('Ganhei o jogo de cartas, jogo de novo amanhã.',
     'Ganhei o jôgo de cartas, jógo de novo amanhã.'),  # control
    ('O jogo de hoje, ele disse, jogo com raça.',
     'O jôgo de hoje, ele disse, jógo com raça.'),  # control
    ('Tem jogo de cartas, jogo com eles e ganho.',
     'Tem jôgo de cartas, jógo com eles e ganho.'),  # control
    ('Tem jogo de cartas, jogo com eles e volto para casa.',
     'Tem jôgo de cartas, jógo com eles e volto para casa.'),  # control
    ('Tem jogo hoje, jogo com meu time e torço.',
     'Tem jôgo hoje, jógo com meu time e torço.'),  # control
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

# A reading that the rules do not reach. The "gosto", "acerto", "troco" and "Tem ..." rows read the
# same on origin/dev; the others read as the verb there.
KNOWN_MISSES = [
    ('Gosto e recomendo.', 'Gósto e recomendo.',
     'a sentence-initial "gosto" before "e" and a verb reads as the noun'),
    ('Jogo da varanda as chaves para ele.', 'Jógo da varanda as chaves para ele.',
     'a word of initial_nouns.voc before da/do is the noun, also when a direct object follows'),
    ('Reforço da minha parte o pedido.', 'Refórço da minha parte o pedido.',
     'a word of initial_nouns.voc before da/do is the noun, also when a direct object follows'),
    ('Erro do começo ao fim quando tento.', 'Érro do comêço ao fim quando tento.',
     'a word of initial_nouns.voc before da/do is the noun, also in "do começo ao fim"'),
    ('Governo da casa com mão firme.', 'Govérno da casa com mão firme.',
     'a word of initial_nouns.voc before da/do is the noun, also when it is the verb'),
    ('Emprego da melhor forma o dinheiro.', 'Emprégo da melhor forma o dinheiro.',
     'a word of initial_nouns.voc before da/do is the noun, also when a direct object follows'),
    ('Tem vezes que erro, erro de novo e acerto.', 'Tem vezes que érro, érro de novo e acérto.',
     'a sentence-final "acerto" after "e" reads as the noun, as on origin/dev'),
    ('Tem bolo, jogo para as crianças e música.', 'Tem bolo, jôgo para as crianças e música.',
     'a list item that repeats no earlier word reads as the verb, as on origin/dev'),
    ('Tem almoço grátis, almoço para os alunos e almoço de gala.',
     'Tem almôço grátis, almôço para os alunos e almôço de gala.',
     'a list whose first item has no preposition after it reads the second item as the verb, as on origin/dev'),
    ('Tem jogo de cartas, jogo de dados e bolo.', 'Tem jôgo de cartas, jôgo de dados e bolo.',
     'a noun in -o after "e" counts as a verb and stops the list rule, as on origin/dev'),
    ('Há jogo para adultos, jogo para crianças e muita diversão.',
     'Há jôgo para adultos, jôgo para crianças e muita diversão.',
     'a list that repeats the noun only twice reads the second item as the verb, as on origin/dev'),
    ('Tem jogo de cartas, jogo com eles e jogo com elas também.',
     'Tem jôgo de cartas, jógo com eles e jógo com elas também.',
     'three list items of the same word read as nouns, also when the later two are verbs'),
    ('Troco do pão sobrou na caixa.', 'Trôco do pão sobrou na caixa.',
     '"troco" is not in initial_nouns.voc, so the sentence-initial noun before "do" reads as the verb'),
]

@pytest.mark.parametrize("sentence,expected", ROWS + [
    pytest.param(sentence, expected, marks=pytest.mark.xfail(strict=True, reason=reason))
    for sentence, expected, reason in KNOWN_MISSES])
def test_reading(sentence, expected):
    assert add_extra_diacritics(sentence, "pt-BR") == expected
