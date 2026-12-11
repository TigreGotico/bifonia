"""Sense cues for colher, pelo and sede on real-text patterns.

The spoon (open ɛ): "colher de chá", "com colher", "meia colher", "em forma de
colher". The contraction por+o: "pelo" the noun (hair) is masculine singular, so
a feminine or plural word before it ("a pelo menos", "ambos pelo") is no
determiner of it, and "tanto pelo X como pelo Y" is the correlative. The seat
(open ɛ): "cidade-sede", "nova sede", "sede social", "para a sede".
"""
import pytest

from bifonia import _strip_edge, guess_sense, proper_flags, tokenize


def _sense(sentence, word):
    words = tokenize(sentence)
    idx = next(i for i, t in enumerate(words) if _strip_edge(t).split("-")[-1] == word)
    return guess_sense(words, idx, proper=proper_flags(sentence)[idx])


@pytest.mark.parametrize("word, sense, sentence", [
    ('colher', 'spoon', 'Junte uma colher de chá de sal à massa.'),
    ('colher', 'spoon', 'Adicione duas colheres... e mais uma colher de sopa de azeite.'),
    ('colher', 'spoon', 'Mexa o molho com uma colher de pau.'),
    ('colher', 'spoon', 'A sopa come-se com colher.'),
    ('colher', 'spoon', 'Basta meia colher de açúcar.'),
    ('colher', 'spoon', 'O bico da ave tem forma de colher.'),
    ('colher', 'spoon', 'Uma pá com o formato de colher.'),
    ('colher', 'spoon', 'Passa-me a colher, por favor.'),
    ('colher', 'spoon', 'A colher caiu ao chão.'),
    ('colher', 'spoon', 'Comprei uma colher de prata na feira.'),
    ('colher', 'spoon', 'Ele bebeu o café e pousou a colher no pires.'),
    ('colher', 'spoon', 'Ponha uma colher de sobremesa de mel no chá.'),
    ('colher', 'spoon', 'O pedreiro alisou o reboco com a colher de pedreiro.'),
    ('colher', 'harvest', 'É tempo de colher as uvas.'),
    ('colher', 'harvest', 'Os agricultores começaram a colher o trigo.'),
    ('colher', 'harvest', 'Vamos colher as laranjas amanhã.'),
    ('colher', 'harvest', 'Antes de colher os frutos, espere que amadureçam.'),
    ('colher', 'harvest', 'Ela voltou a colher flores no campo.'),
    ('colher', 'harvest', 'É preciso colher amostras de sangue.'),
    ('colher', 'harvest', 'Pretendem colher informações sobre o caso.'),
    ('colher', 'harvest', 'Saiu cedo para colher cogumelos.'),
    ('colher', 'harvest', 'Quem semeia ventos há de colher tempestades.'),
    ('colher', 'harvest', 'Não deixem de colher os louros da vitória.'),
    ('colher', 'harvest', 'Os investigadores vão colher depoimentos das testemunhas.'),
    ('pelo', 'by_the', 'Passámos pelo centro da cidade.'),
    ('pelo', 'by_the', 'Ganharam a pelo menos três jogos.'),
    ('pelo', 'by_the', 'Remontam a pelo menos mil anos.'),
    ('pelo', 'by_the', 'Isso deve-se tanto pelo preço como pela qualidade.'),
    ('pelo', 'by_the', 'O prémio foi atribuído a ambos pelo trabalho conjunto.'),
    ('pelo', 'by_the', 'Muitas delas pelo próprio autor.'),
    ('pelo', 'by_the', 'O livro foi escrito pelo professor.'),
    ('pelo', 'by_the', 'Obrigado pelo jantar.'),
    ('pelo', 'by_the', 'Lutaram pelo direito ao voto.'),
    ('pelo', 'by_the', 'Ele entrou pelo portão principal.'),
    ('pelo', 'by_the', 'Pelo menos tentámos.'),
    ('pelo', 'by_the', 'Foi eleito pelo povo.'),
    ('pelo', 'by_the', 'A guerra fria terminou pelo colapso da União Soviética.'),
    ('pelo', 'hair', 'O cão tem o pelo muito comprido.'),
    ('pelo', 'hair', 'Encontrei um pelo na sopa.'),
    ('pelo', 'hair', 'O pelo do gato está a cair.'),
    ('pelo', 'hair', 'É um cão de pelo curto.'),
    ('pelo', 'hair', 'Ela escova o pelo do cavalo todos os dias.'),
    ('pelo', 'hair', 'O urso tem pelo espesso.'),
    ('pelo', 'hair', 'Cada pelo do animal foi analisado.'),
    ('pelo', 'hair', 'Esse pelo é macio.'),
    ('pelo', 'hair', 'O seu pelo brilhava ao sol.'),
    ('pelo', 'hair', 'Um pelo branco ficou no casaco.'),
    ('sede', 'seat', 'A empresa mudou a sede para Lisboa.'),
    ('sede', 'seat', 'Brasília foi cidade-sede do torneio.'),
    ('sede', 'seat', 'A FIFA procura uma nova sede para os jogos.'),
    ('sede', 'seat', 'O clube reuniu-se na sua sede social.'),
    ('sede', 'seat', 'Voltaram todos para a sede.'),
    ('sede', 'seat', 'A sede governamental foi ocupada.'),
    ('sede', 'seat', 'A sede da empresa fica no Porto.'),
    ('sede', 'seat', 'Os manifestantes concentraram-se junto da sede do partido.'),
    ('sede', 'seat', 'A ONU tem sede em Nova Iorque.'),
    ('sede', 'seat', 'Fomos à sede do sindicato.'),
    ('sede', 'seat', 'A sede do banco foi assaltada.'),
    ('sede', 'seat', 'O município é sede de concelho.'),
    ('sede', 'thirst', 'Tenho muita sede.'),
    ('sede', 'thirst', 'Estou com sede.'),
    ('sede', 'thirst', 'Bebeu um copo de água para matar a sede.'),
    ('sede', 'thirst', 'Morria de sede no deserto.'),
    ('sede', 'thirst', 'A sede de poder corrompeu-o.'),
    ('sede', 'thirst', 'O calor dá sede.'),
    ('sede', 'thirst', 'Vamos saciar a sua sede.'),
    ('sede', 'thirst', 'Ninguém tem sede agora.'),
    ('sede', 'thirst', 'A sede apertava e não havia água.'),
    ('sede', 'thirst', 'Posso tirar-lhe a sede.'),
    ('sede', 'thirst', 'Ele tem sede de vingança.'),
    ('sede', 'thirst', 'Sentiste fome ou sede?'),
    ('sede', 'thirst', 'A tua sede aumenta cada dia.'),
    ('sede', 'be', 'Sede bem-vindos.'),
    ('sede', 'be', 'Sede bem-vindos à nossa casa.'),
    ('sede', 'be', 'Sede felizes.'),
    ('sede', 'be', 'Sede pacientes, por favor.'),
    ('sede', 'be', 'Sede vós bem-vindos.'),
    ('sede', 'be', 'Por favor, sede bem-vindos.'),
    ('sede', 'seat', 'Sede social da empresa foi transferida.'),
    ('sede', 'seat', 'Sede da empresa fica em Lisboa.'),
    ('sede', 'thirst', 'Sede de poder corrompe quem não tem valores.'),
    ('sede', 'thirst', 'Sede intensa pode ser sinal de diabetes.'),
    ('pelo', 'hair', 'Gosto de montar a pelo.'),
    ('pelo', 'hair', 'Cavalgou a pelo até à aldeia.'),
    ('pelo', 'hair', 'Andava a pelo pelos campos.'),
    ('sede', 'thirst', 'Bebeu para a sede passar.'),
    ('sede', 'thirst', 'Deram-lhe água para a sede.'),
    ('sede', 'thirst', 'Remédio para a sede excessiva.'),
    ('sede', 'thirst', 'Dei-lhe um copo para a sede.'),
    ('sede', 'thirst', 'Foi buscar água para a sede.'),
    ('sede', 'thirst', 'Vou beber para a sede passar.'),
    ('sede', 'thirst', 'Vamos beber água para a sede.'),
    ('sede', 'thirst', 'Foram comprar sumo para a sede.'),
    ('sede', 'thirst', 'Voltou a beber um copo para a sede.'),
    ('sede', 'seat', 'Seguiu para a sede.'),
])
def test_sense(word, sense, sentence):
    assert _sense(sentence, word) == sense


@pytest.mark.parametrize("sentence", [
    "O agricultor quer colher de manhã cedo.",
    "Começaram a colher de madrugada.",
    "Vão colher de manhã.",
    "Voltaram a colher de propósito as peras.",
])
def test_colher_de_time_is_the_verb(sentence):
    assert _sense(sentence, "colher") == "harvest"


@pytest.mark.parametrize("sentence", [
    "A colher de manhã estava suja.",
    "A colher de novo estava na gaveta.",
    "Lavei a colher de noite.",
    "Uma colher de manhã chega para o xarope.",
    "Usei a colher de vez em quando.",
    "Ele tem uma colher de dia e outra de noite.",
])
def test_colher_de_time_after_determiner_is_the_spoon(sentence):
    assert _sense(sentence, "colher") == "spoon"


@pytest.mark.parametrize("sentence", [
    "Não a colher, a casa.",
    "Nunca a colher muito grande.",
    "Quando a colher muito cresce, paro.",
])
def test_colher_before_comma_adjective_or_finite_verb_is_the_spoon(sentence):
    assert _sense(sentence, "colher") == "spoon"


@pytest.mark.parametrize("sentence", [
    "Dá-me a colher, a faca e o garfo.",
    "Lavei a colher, a tigela.",
])
def test_colher_before_comma_and_noun_list_is_the_spoon(sentence):
    assert _sense(sentence, "colher") == "spoon"


@pytest.mark.parametrize("sentence", [
    "Começaram a colher muito tarde.",
    "Andavam a colher muito alegres.",
])
def test_colher_muito_after_a_control_verb_is_the_harvest(sentence):
    # "muito" modifies the infinitive.
    assert _sense(sentence, "colher") == "harvest"


@pytest.mark.parametrize("sentence", [
    "A criança a colher muito sente.",
    "Quando a colher muito cresce",
])
def test_colher_muito_at_the_sentence_end_does_not_crash(sentence):
    # The sense of these is not decided; the rule must not read past the end.
    assert _sense(sentence, "colher") in ("harvest", "spoon")


@pytest.mark.parametrize("sentence", [
    "Foram a colher, a apanhar e a secar o milho.",
    "Começou a colher, com cuidado, os tomates.",
    "Andam a colher muito bons frutos.",
    "Eles vão a colher muito trigo.",
    "Ele andava a colher muitos tomates.",
    "Elas começaram a colher muita fruta.",
])
def test_colher_infinitive_before_comma_or_muito_object_is_the_harvest(sentence):
    assert _sense(sentence, "colher") == "harvest"


@pytest.mark.parametrize("sentence", [
    "Vamos a colher, os tomates estão maduros.",
    "Vou a colher, o tempo está bom.",
    "Vão a colher, a chuva parou.",
    "Saímos a colher, o sol já nasceu.",
    "Passaram a tarde a colher, a avó cozinhou.",
    "Ajudei a colher, o meu pai pediu.",
    "Ensinou-me a colher, a minha avó.",
    "Foi a colher, a Maria ficou.",
    "Vieram a colher, os vizinhos também.",
    "Vamos a colher, a uva está pronta.",
    "Ele foi a colher, os filhos ficaram em casa.",
    "Aprendi a colher as azeitonas com o meu avô.",
    "A criança a colher muito sente frio.",
])
def test_colher_after_a_motion_or_help_verb_before_a_clause_is_the_harvest(sentence):
    assert _sense(sentence, "colher") == "harvest"


@pytest.mark.parametrize("sentence", [
    "Comprei a colher, as uvas e as maçãs.",
    "Perdi a colher, a tigela.",
    "Comeu com a colher, a faca e o garfo.",
    "Não encontro a colher, a tigela nem o prato.",
])
def test_colher_after_a_transitive_verb_before_a_noun_list_is_the_spoon(sentence):
    assert _sense(sentence, "colher") == "spoon"


@pytest.mark.parametrize("sentence", [
    "Começam a colher de manhã.",
    "Começámos a colher de madrugada.",
    "Vou começar a colher de manhã.",
    "Vamos começar a colher de manhã.",
    "Ele quer começar a colher de tarde.",
    "Devem começar a colher de madrugada.",
    "Continuam a colher de noite.",
    "Andam a colher de dia.",
    "Puseram-se a colher de madrugada.",
    "Pôs-se a colher de manhã.",
    "Puseram-se a colher de noite.",
    "Ficou a colher de véspera.",
    "Estão a colher de manhã.",
    "Estou a colher de manhã.",
    "Estava a colher de tarde.",
    "Voltou a colher de novo.",
])
def test_colher_de_time_after_control_verb_form_is_the_verb(sentence):
    assert _sense(sentence, "colher") == "harvest"


@pytest.mark.parametrize("sentence", [
    "Está a colher na gaveta?",
    "Estava a colher em cima da mesa.",
    "Ficou a colher na panela.",
    "Anda a colher perdida pela casa.",
    "Ficaram a colher e o garfo na mesa.",
    "Estão a colher e a faca sujas.",
    "A sopa está a colher fria.",
    "Fica a colher dentro do copo.",
    "Volta a colher para a gaveta.",
    "Onde ficou a colher?",
    "Está a colher lavada.",
    "Estava a colher partida.",
    "Continua a colher na mesa.",
])
def test_colher_after_aspect_verb_without_de_time_is_the_spoon(sentence):
    assert _sense(sentence, "colher") == "spoon"


@pytest.mark.parametrize("sentence", [
    "Vou começar a usar a colher de pau.",
    "Quero começar com a colher de sopa.",
    "Ele pôs a colher de lado.",
    "Pôs-se a colher na gaveta.",
    "Vou buscar a colher de manhã cedo.",
])
def test_colher_after_control_verb_with_a_spoon_object_is_the_spoon(sentence):
    assert _sense(sentence, "colher") == "spoon"


@pytest.mark.parametrize("sentence", [
    pytest.param("Estão a colher maçãs.", marks=pytest.mark.xfail(strict=True, reason="bifonia#205")),
    pytest.param("Andam a colher azeitona.", marks=pytest.mark.xfail(strict=True, reason="bifonia#205")),
])
def test_colher_object_after_aspect_verb_is_the_verb(sentence):
    assert _sense(sentence, "colher") == "harvest"


@pytest.mark.parametrize("sentence", [
    "Passa a colher de novo.",
    "Dá-me a colher de novo.",
    "Trouxe a colher de manhã.",
])
def test_colher_de_time_after_passar_dar_trazer_is_the_spoon(sentence):
    assert _sense(sentence, "colher") == "spoon"


@pytest.mark.parametrize("sentence", [
    "Acabei de a colher, a fruta.",
    "Depois de a colher, a Maria e o João saíram.",
    "Para a colher, o João e a Ana vieram.",
    "Ao a colher, a fruta e a folha caíram.",
])
def test_colher_after_a_preposition_is_the_clitic_and_the_harvest(sentence):
    assert _sense(sentence, "colher") == "harvest"


@pytest.mark.parametrize("sentence", [
    "Desataram a colher, as uvas e os figos.",
    "Desataram a colher, a fruta.",
    "Tornou o povo a colher, a uva e o figo.",
    "Ensinou-lhe o pai a colher, a fruta.",
    "Foram-se a colher, a uva e o figo.",
    "Eles foram a colher, a uva e o figo.",
])
def test_colher_after_a_listed_governor_before_a_list_is_the_harvest(sentence):
    assert _sense(sentence, "colher") == "harvest"


@pytest.mark.parametrize("sentence", [
    "Pus a colher, a faca e o garfo na mesa.",
    "Põe a colher, a faca e o garfo na mesa.",
    "Ponho a colher, a faca e o garfo na gaveta.",
    "Meti a colher, o garfo e a faca na gaveta.",
    "Mete a colher, o garfo e a faca na gaveta.",
    "Ele meteu a colher, a faca e o garfo no bolso.",
    "Mandei a colher, o prato e o copo para a cozinha.",
    "Manda a colher, o prato e o copo para a cozinha.",
    "Mandei-lhe a colher, a faca e o garfo.",
    "Pus-lhe a colher, a faca e o garfo ao lado.",
    "Pus na mesa a colher, a faca e o garfo.",
    "Mete na gaveta a colher, o garfo e a faca.",
    "Todo o dia a colher, o garfo e a faca ficaram na mesa.",
    "A tarde a colher, a faca e o garfo ficaram ali.",
    "Põe-se a colher, a faca e o garfo à direita do prato.",
    "Mete-se a colher, o garfo e a faca na gaveta de cima.",
    "Quando se põe a colher, a faca e o garfo na mesa, começa o jantar.",
    "Aqui se põe a colher, a faca e o garfo.",
    "Mandou-me a colher, a faca e o garfo pelo correio.",
    "Mandou-nos a colher, o prato e o copo.",
    "Meteram-me a colher, o garfo e a faca no saco.",
    "Te mandei a colher, o prato e o copo.",
    "Se pus a colher, a faca e o garfo na mesa, foi por hábito.",
    "Durante a tarde a colher, a faca e o garfo ficaram na mesa.",
    "De manhã a colher, o garfo e a faca já estavam na mesa.",
    "Ontem à noite a colher, a faca e o garfo estavam na mesa.",
])
def test_colher_as_the_object_of_a_verb_without_a_governor_is_the_spoon(sentence):
    assert _sense(sentence, "colher") == "spoon"


@pytest.mark.parametrize("sentence", [
    "Essa foi a colher de cima.",
    "Foi a colher de cima que caiu.",
    "O que partiu foi a colher de cima.",
    "Foram a colher de cima e o garfo que caíram.",
    "Foi a colher de leve que ela pousou.",
    "Sai primeiro a colher de cima.",
    "Vai a colher de cima para a gaveta.",
    "Vem a colher de cima na caixa.",
    "Ajuda a colher de cima a não cair.",
])
def test_colher_de_after_a_motion_form_or_noun_is_the_spoon(sentence):
    assert _sense(sentence, "colher") == "spoon"

