"""The pt-BR misses of the bifonia_test set (forma, sede, apoio, rodo, bolo, cerca, tropeço,
este) and the frames where a wrong mark would be worse than none.

Readings: Wiktionary (en) pt-BR and pt-PT lines, Priberam marks and Michaelis. Open vowel =
acute, closed = circumflex. A noun with a closed vowel is marked closed, except apoio and
bolo, which stay bare because tugaphone reads them closed. The verb is marked open only on a
direct first-person or 3sg cue. A sentence that gives no cue stays unmarked, as on dev.
"""
import csv
from pathlib import Path

import pytest

import bifonia.data
from bifonia import AMBIGUOUS_WORDS, HOMOGRAPHS, add_extra_diacritics

# (sentence, pt-BR output, pt-PT output)
CASES = [
    ('Nós prestamos apoio técnico.', 'Nós prestamos apoio técnico.', 'Nós prestamos apoio técnico.'),
    ('Apoio ao cliente: ligue 0800.', 'Apoio ao cliente: ligue 0800.', 'Apoio ao cliente: ligue 0800.'),
    ('Apoio social não deverá tardar.', 'Apoio social não deverá tardar.', 'Apoio social não deverá tardar.'),
    ('Apoio escolar para o seu filho.', 'Apoio escolar para o seu filho.', 'Apoio escolar para o seu filho.'),
    ('Nós oferecemos apoio 24 horas.', 'Nós oferecemos apoio 24 horas.', 'Nós oferecemos apoio 24 horas.'),
    ('Eu peço apoio.', 'Eu peço apoio.', 'Eu peço apoio.'),
    ('Centro de dia para apoio a idosos.', 'Centro de dia para apoio a idosos.', 'Centro de dia para apoio a idosos.'),
    ('Eu quero bolo.', 'Eu quero bolo.', 'Eu quero bolo.'),
    ('Eu faço bolo todo domingo.', 'Eu faço bolo todo domingo.', 'Eu faço bolo todo domingo.'),
    ('Eu comi bolo ontem.', 'Eu comi bolo ontem.', 'Eu comi bolo ontem.'),
    ('Eu amo bolo.', 'Eu amo bolo.', 'Eu amo bolo.'),
    ('Nós servimos bolo e café.', 'Nós servimos bolo e café.', 'Nós servimos bolo e café.'),
    ('Que bolo bonito!', 'Que bolo bonito!', 'Que bolo bonito!'),
    ('Quando faço bolo, sobra sempre.', 'Quando faço bolo, sobra sempre.', 'Quando faço bolo, sobra sempre.'),
    ('Eu o apoio em tudo.', 'Eu o apóio em tudo.', 'Eu o apoio em tudo.'),
    ('Peço apoio, e apoio quem precisa.', 'Peço apoio, e apoio quem precisa.', 'Peço apoio, e apoio quem precisa.'),
    ('Tropeço na cadeira e caio.', 'Tropêço na cadeira e caio.', 'Tropêço na cadeira e caio.'),
    ('Cerca de um mês depois, o pedido chegou.', 'Cêrca de um mês depois, o pedido chegou.', 'Cêrca de um mês depois, o pedido chegou.'),
    ('Estima-se que cerca de metade dos casos seja evitável.', 'Estima-se que cêrca de metade dos casos seja evitável.', 'Estima-se que cêrca de metade dos casos seja evitável.'),
    ('Acho que cerca de dez pessoas vêm.', 'Acho que cêrca de dez pessoas vêm.', 'Acho que cêrca de dez pessoas vêm.'),
    ('Eu esperei cerca de uma hora.', 'Eu esperei cêrca de uma hora.', 'Eu esperei cêrca de uma hora.'),
    ('O mar cerca a ilha.', 'O mar cérca a ilha.', 'O mar cérca a ilha.'),
    ('O silêncio que nos cerca é pesado.', 'O silêncio que nos cérca é pesado.', 'O silêncio que nos cérca é pesado.'),
    ('Uma aura de mistério o cerca.', 'Uma aura de mistério o cérca.', 'Uma aura de mistério o cérca.'),
    ('Ele cerca o terreno com arame.', 'Ele cérca o terreno com arame.', 'Ele cérca o terreno com arame.'),
    ('Por outro lado, este ano foi melhor.', 'Por outro lado, este ano foi melhor.', 'Por outro lado, este ano foi melhor.'),
    ('Na sua região este produto está em promoção.', 'Na sua região este produto está em promoção.', 'Na sua região este produto está em promoção.'),
    ('Nesta zona este problema é comum.', 'Nesta zona este problema é comum.', 'Nesta zona este problema é comum.'),
    ('No Nordeste este problema é antigo.', 'No Nordeste este problema é antigo.', 'No Nordeste este problema é antigo.'),
    ('No Sudeste, este ano choveu muito.', 'No Sudeste, este ano choveu muito.', 'No Sudeste, este ano choveu muito.'),
    ('Este cardeal foi eleito papa.', 'Este cardeal foi eleito papa.', 'Este cardeal foi eleito papa.'),
    ('Quanto a este, de nada serve.', 'Quanto a este, de nada serve.', 'Quanto a este, de nada serve.'),
    ('Dei o livro a este de quem te falei.', 'Dei o livro a este de quem te falei.', 'Dei o livro a este de quem te falei.'),
    ('Giro o boião com as duas mãos e rodo a tampa.', 'Giro o boião com as duas mãos e rôdo a tampa.', 'Giro o boião com as duas mãos e rôdo a tampa.'),
    ('Norte e este são pontos.', 'Norte e este são pontos.', 'Norte e este são pontos.'),
    ('Este e oeste são pontos cardeais.', 'Éste e oeste são pontos cardeais.', 'Éste e oeste são pontos cardeais.'),
    ('A zona este da cidade é mais pobre.', 'A zona éste da cidade é mais pobre.', 'A zona éste da cidade é mais pobre.'),
    ('Vivo no este de França.', 'Vivo no éste de França.', 'Vivo no éste de França.'),
    ('Ele vive a este de Paris.', 'Ele vive a este de Paris.', 'Ele vive a este de Paris.'),
    ('Vou ao este do país.', 'Vou ao éste do país.', 'Vou ao éste do país.'),
    ('Fica na zona este.', 'Fica na zona éste.', 'Fica na zona éste.'),
    ('preciso de uma forma redonda para fazer este cheesecake.', 'preciso de uma fôrma redonda para fazer este cheesecake.', 'preciso de uma fôrma redonda para fazer este cheesecake.'),
    ('Coloque a massa numa forma redonda.', 'Coloque a massa numa fôrma redonda.', 'Coloque a massa numa fôrma redonda.'),
    ('Use uma forma redonda de 20 cm.', 'Use uma fôrma redonda de 20 cm.', 'Use uma fôrma redonda de 20 cm.'),
    ('A forma do produto é redonda.', 'A fórma do produto é redonda.', 'A fórma do produto é redonda.'),
    ('Estamos com sede em São Paulo.', 'Estamos com séde em São Paulo.', 'Estamos com séde em São Paulo.'),
    ('Estamos com sede nova na Avenida Paulista.', 'Estamos com séde nova na Avenida Paulista.', 'Estamos com séde nova na Avenida Paulista.'),
    ('Estou com sede na sede do clube.', 'Estou com sêde na séde do clube.', 'Estou com sêde na séde do clube.'),
    ('Estamos com sede perto da sede da empresa.', 'Estamos com sêde perto da séde da empresa.', 'Estamos com sêde perto da séde da empresa.'),
    ('Eu apoio a sua decisão.', 'Eu apóio a sua decisão.', 'Eu apoio a sua decisão.'),
    ('Eu apoio vocês e agradeço o apoio.', 'Eu apóio vocês e agradeço o apoio.', 'Eu apoio vocês e agradeço o apoio.'),
    ('Apoio o governo.', 'Apóio o govêrno.', 'Apoio o govêrno.'),
    ('Não apoio essa ideia.', 'Não apóio essa ideia.', 'Não apoio essa ideia.'),
    ('Eu me apoio na parede.', 'Eu me apóio na parede.', 'Eu me apoio na parede.'),
    ('Eu apoio-me na bengala.', 'Eu apóio-me na bengala.', 'Eu apoio-me na bengala.'),
    ('Eu tropeço sempre nesse degrau.', 'Eu tropéço sempre nesse degrau.', 'Eu tropéço sempre nesse degrau.'),
    ('Eu rodo o programa de novo.', 'Eu ródo o programa de novo.', 'Eu ródo o programa de novo.'),
    ('Eu bolo um plano melhor.', 'Eu bólo um plano melhor.', 'Eu bólo um plano melhor.'),
    ('Ela cerca-se de bons amigos.', 'Ela cérca-se de bons amigos.', 'Ela cérca-se de bons amigos.'),
    ('A cerca do quintal é de madeira.', 'A cêrca do quintal é de madeira.', 'A cêrca do quintal é de madeira.'),
    ('Pulei a cerca.', 'Pulei a cêrca.', 'Pulei a cêrca.'),
    ('Ele comprou o bolo e eu comprei o pão.', 'Ele comprou o bolo e eu comprei o pão.', 'Ele comprou o bolo e eu comprei o pão.'),
    ('Eu apoio o projeto.', 'Eu apóio o projeto.', 'Eu apoio o projeto.'),
    ('O apoio dos pais é importante.', 'O apoio dos pais é importante.', 'O apoio dos pais é importante.'),
    ('Passe o rodo no box.', 'Passe o rôdo no box.', 'Passe o rôdo no box.'),
    ('O bolo de chocolate acabou.', 'O bolo de chocolate acabou.', 'O bolo de chocolate acabou.'),
    ('Foi só um tropeço sem importância.', 'Foi só um tropêço sem importância.', 'Foi só um tropêço sem importância.'),
    ('Este produto está em promoção.', 'Este produto está em promoção.', 'Este produto está em promoção.'),
    ('A loja fica na zona este da cidade.', 'A loja fica na zona éste da cidade.', 'A loja fica na zona éste da cidade.'),
    ('O sol nasce no este.', 'O sol nasce no éste.', 'O sol nasce no éste.'),
    ('A cerca elétrica protege o sítio.', 'A cêrca elétrica protege o sítio.', 'A cêrca elétrica protege o sítio.'),
    ('Cerca de dez pessoas vieram.', 'Cêrca de dez pessoas vieram.', 'Cêrca de dez pessoas vieram.'),
    ('Estou com muita sede depois da corrida.', 'Estou com muita sêde depois da corrida.', 'Estou com muita sêde depois da corrida.'),
    ('A sede da empresa fica no centro.', 'A séde da empresa fica no centro.', 'A séde da empresa fica no centro.'),
    ('A empresa está com sede em Lisboa.', 'A empresa está com séde em Lisboa.', 'A empresa está com séde em Lisboa.'),
    ('Tenho sede de justiça.', 'Tenho sêde de justiça.', 'Tenho sêde de justiça.'),
    ('A sede social fica no centro.', 'A séde social fica no centro.', 'A séde social fica no centro.'),
    ('Unte a forma antes de assar a massa.', 'Unte a fôrma antes de assar a massa.', 'Unte a fôrma antes de assar a massa.'),
    ('Esta forma de bolo é de alumínio.', 'Esta fôrma de bolo é de alumínio.', 'Esta fôrma de bolo é de alumínio.'),
    ('Ele mudou a forma de pensar.', 'Ele mudou a fórma de pensar.', 'Ele mudou a fórma de pensar.'),
    ('O almoço de Ano Novo tem bolo-rei e café.', 'O almôço de Ano Novo tem bolo-rei e café.', 'O almôço de Ano Novo tem bolo-rei e café.'),
    ('Tópo a tua sugestão e apoio-a sem reservas.', 'Tópo a tua sugestão e apóio-a sem reservas.', 'Tópo a tua sugestão e apoio-a sem reservas.'),
    ('Vai de este a oeste.', 'Vai de éste a oeste.', 'Vai de éste a oeste.'),
    ('Ele cerca-se de bons amigos.', 'Ele cérca-se de bons amigos.', 'Ele cérca-se de bons amigos.'),
    ('Um entorno modesto cerca a antiga fábrica têxtil.', 'Um entôrno modesto cérca a antiga fábrica têxtil.', 'Um entôrno modesto cérca a antiga fábrica têxtil.'),
    ("É a palavra 'cerca' que procuro.", "É a palavra 'cêrca' que procuro.", "É a palavra 'cêrca' que procuro."),
    ('O problema é o cerca.', 'O problema é o cêrca.', 'O problema é o cêrca.'),
    ('Oxalá sobre fruta para o bolo-rei.', 'Oxalá sóbre fruta para o bolo-rei.', 'Oxalá sóbre fruta para o bolo-rei.'),
    ('Sópro o balão até ele ganhar forma redonda.', 'Sópro o balão até ele ganhar fórma redonda.', 'Sópro o balão até ele ganhar fórma redonda.'),
    ('O produto tem uma forma redonda.', 'O produto tem uma fórma redonda.', 'O produto tem uma fórma redonda.'),
    ('O relógio tem uma forma redonda.', 'O relógio tem uma fórma redonda.', 'O relógio tem uma fórma redonda.'),
    ('A pizza tem uma forma redonda.', 'A pizza tem uma fórma redonda.', 'A pizza tem uma fórma redonda.'),
    ('A mesa tem uma forma redonda.', 'A mesa tem uma fórma redonda.', 'A mesa tem uma fórma redonda.'),
    ('O rosto dela tem uma forma redonda.', 'O rosto dela tem uma fórma redonda.', 'O rosto dela tem uma fórma redonda.'),
    ('A embalagem tem uma forma redonda para facilitar o transporte.', 'A embalagem tem uma fórma redonda para facilitar o transporte.', 'A embalagem tem uma fórma redonda para facilitar o transporte.'),
    ('É uma forma redonda de dizer as coisas.', 'É uma fórma redonda de dizer as coisas.', 'É uma fórma redonda de dizer as coisas.'),
    ('A forma redonda é a melhor para este bolo.', 'A fórma redonda é a melhor para este bolo.', 'A fórma redonda é a melhor para este bolo.'),
    ('Estou com sede na sede.', 'Estou com sêde na séde.', 'Estou com sêde na séde.'),
    ('Na nossa região este é o produto mais vendido.', 'Na nossa região este é o produto mais vendido.', 'Na nossa região este é o produto mais vendido.'),
    ('Na minha zona este é o melhor restaurante.', 'Na minha zona este é o melhor restaurante.', 'Na minha zona este é o melhor restaurante.'),
    ('No setor este é o melhor preço.', 'No setor este é o melhor preço.', 'No setor este é o melhor preço.'),
    ('No litoral este é o destino mais procurado.', 'No litoral este é o destino mais procurado.', 'No litoral este é o destino mais procurado.'),
    ('Nessa região este e outros problemas são comuns.', 'Nessa região este e outros problemas são comuns.', 'Nessa região este e outros problemas são comuns.'),
    ('Choveu no sul e este ano a seca voltou.', 'Choveu no sul e este ano a seca voltou.', 'Choveu no sul e este ano a seca voltou.'),
    ('A zona oeste e este bairro são perigosos.', 'A zona oeste e este bairro são perigosos.', 'A zona oeste e este bairro são perigosos.'),
    ('Olha para este de aqui.', 'Ólha para este de aqui.', 'Ólha para este de aqui.'),
    ('Prefiro aquele a este da esquerda.', 'Prefiro aquele a este da esquerda.', 'Prefiro aquele a este da esquerda.'),
    ('Passa a bola para este de azul.', 'Passa a bóla para este de azul.', 'Passa a bóla para este de azul.'),
    ('Fui eu o apoio dela durante anos.', 'Fui eu o apoio dela durante anos.', 'Fui eu o apoio dela durante anos.'),
    ('Sou eu o tropeço dele.', 'Sou eu o tropêço dele.', 'Sou eu o tropêço dele.'),
    ('Eu até bolo fiz para ele!', 'Eu até bolo fiz para ele!', 'Eu até bolo fiz para ele!'),
    ('Bolo todos os dias engorda.', 'Bolo todos os dias engorda.', 'Bolo todos os dias engorda.'),
    ('Bolo esse eu não como.', 'Bolo esse eu não como.', 'Bolo esse eu não como.'),
    ('Tropeço no clássico custa a liderança ao time.', 'Tropêço no clássico custa a liderança ao time.', 'Tropêço no clássico custa a liderança ao time.'),
    ('Tropeço na estreia preocupa a torcida.', 'Tropêço na estreia preocupa a torcida.', 'Tropêço na estreia preocupa a torcida.'),
    ('A casa tem cerca a toda a volta.', 'A casa tem cêrca a toda a volta.', 'A casa tem cêrca a toda a volta.'),
    ('Havia cerca a toda a volta do terreno.', 'Havia cêrca a toda a volta do terreno.', 'Havia cêrca a toda a volta do terreno.'),
    ('Fiz uma pequena cerca a toda a volta.', 'Fiz uma pequena cêrca a toda a volta.', 'Fiz uma pequena cêrca a toda a volta.'),
    ('Dei a este de presente um relógio.', 'Dei a este de presente um relógio.', 'Dei a este de presente um relógio.'),
    ('Leva este para leste.', 'Leva este para leste.', 'Leva este para leste.'),
    ('Ficamos a este de Lisboa.', 'Ficamos a este de Lisboa.', 'Ficamos a este de Lisboa.'),
    ('Bolo de chocolate é bom.', 'Bolo de chocolate é bom.', 'Bolo de chocolate é bom.'),
    ('Eu sempre bolo de chocolate peço.', 'Eu sempre bolo de chocolate peço.', 'Eu sempre bolo de chocolate peço.'),
    ('Um tropeço na estreia.', 'Um tropêço na estreia.', 'Um tropêço na estreia.'),
    ('Eu nunca tropeço.', 'Eu nunca tropéço.', 'Eu nunca tropéço.'),
    ('Quem os cerca?', 'Quem os cérca?', 'Quem os cérca?'),
    ('O cão cerca as ovelhas.', 'O cão cérca as ovelhas.', 'O cão cérca as ovelhas.'),
]


@pytest.mark.parametrize("sentence, br, pt", CASES)
def test_marks(sentence, br, pt):
    assert add_extra_diacritics(sentence, "pt-BR") == br
    assert add_extra_diacritics(sentence) == pt


def test_lect_sense_marks_rows_name_a_roster_sense_and_a_source():
    path = Path(bifonia.data.__file__).parent / "data" / "lect_sense_marks.csv"
    with path.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 6
    for row in rows:
        assert row["word"] in AMBIGUOUS_WORDS
        assert row["sense"] in HOMOGRAPHS[row["word"]]
        assert row["form"] and row["source"].strip() and row["reason"].strip()
    assert {(r["lang"], r["word"]) for r in rows} == {("pt-BR", "apoio"), ("pt-UY", "apoio"),
                                                      ("pt-BR", "demos"), ("pt-UY", "demos"),
                                                      ("pt-BR", "logo"), ("pt-UY", "logo")}


@pytest.mark.parametrize("lang", ["pt-BR", "pt-BR-x-rj", "pt-UY"])
def test_apoio_verb_open_in_brazil_and_uruguay(lang):
    assert add_extra_diacritics("Eu apoio a sua decisão.", lang) == "Eu apóio a sua decisão."


def test_este_demonstrative_takes_the_determiner_pos():
    from bifonia import guess_sense, tokenize
    words = tokenize("Este livro é meu.")
    assert guess_sense(words, 0, postag="DET") == "this"
    assert guess_sense(words, 0, postag="NOUN") == "east"


def test_guess_pos_agrees_with_the_sense():
    from bifonia import guess_pos, tokenize
    assert guess_pos(tokenize("Este livro é meu."), 0) == "DET"
    assert guess_pos(tokenize("Eu apoio a decisão."), 1) == "VERB"
    assert guess_pos(tokenize("O apoio dela."), 1) == "NOUN"
