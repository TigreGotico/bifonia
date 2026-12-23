"""controlo, reembolso, concerto, endereço, segredo, confesso and demos.

The sense of each sentence comes from its meaning. The marks are written here by hand
(acute = open vowel, circumflex = closed vowel) and are not read from the code.
Sources: the noun and adjective readings are the pt-PT rows of the unified pronunciation
lexicon; the open vowel of a stem-stressed first-conjugation present is Cunha & Cintra,
Nova Gramática do Português Contemporâneo, p. 429 and p. 431; demos is p. 85, obs. 3.
"""
import re

import pytest

from bifonia import add_extra_diacritics, guess_sense, tokenize

MARK = {
    ("controlo", "control"): "contrôlo", ("controlo", "oversee"): "contrólo",
    ("reembolso", "refund"): "reembôlso", ("reembolso", "reimburse"): "reembólso",
    ("concerto", "concert"): "concêrto", ("concerto", "arrange"): "concérto",
    ("endereço", "address"): "enderêço", ("endereço", "direct"): "enderéço",
    ("segredo", "secret"): "segrêdo", ("segredo", "whisper"): "segrédo",
    ("confesso", "confess"): "confésso", ("confesso", "confessed"): "confêsso",
    ("demos", "gave"): "démos", ("demos", "give_subj"): "dêmos",
}

# (sentence, the senses of the word, in order of appearance)
CASES = [
    ("O controlo de qualidade é rigoroso.", ["control"]),
    ("O controlo final é da gerência.", ["control"]),
    ("Perdemos o controlo do carro na curva.", ["control"]),
    ("O controlo de acessos é feito à entrada.", ["control"]),
    ("A empresa reforçou o controlo das contas.", ["control"]),
    ("Há um controlo de temperatura em cada sala.", ["control"]),
    ("Eu controlo as entradas e as saídas.", ["oversee"]),
    ("Eu controlo o stock, mas o controlo final é da gerência.", ["oversee", "control"]),
    ("Eu controlo a temperatura da sala.", ["oversee"]),
    ("Eu controlo todos os pagamentos.", ["oversee"]),
    ("Eu controlo-os de perto.", ["oversee"]),
    ("Eu controlo o orçamento da casa.", ["oversee"]),
    ("O reembolso do valor demora cinco dias úteis.", ["refund"]),
    ("Pedi um reembolso da encomenda.", ["refund"]),
    ("O reembolso chega à sua conta em cinco dias.", ["refund"]),
    ("Qual é o prazo do reembolso?", ["refund"]),
    ("Recebi o reembolso do bilhete ontem.", ["refund"]),
    ("A loja garante o reembolso total.", ["refund"]),
    ("Eu reembolso o valor amanhã.", ["reimburse"]),
    ("Eu reembolso o cliente e o reembolso chega em cinco dias.", ["reimburse", "refund"]),
    ("Eu reembolso a encomenda hoje.", ["reimburse"]),
    ("Eu reembolso as despesas de viagem.", ["reimburse"]),
    ("Eu reembolso-lhe o dinheiro hoje.", ["reimburse"]),
    ("Eu reembolso o cliente por transferência.", ["reimburse"]),
    ("O concerto começa às nove.", ["concert"]),
    ("Fomos a um concerto de piano.", ["concert"]),
    ("O concerto de domingo esgotou.", ["concert"]),
    ("Comprei dois bilhetes para o concerto.", ["concert"]),
    ("Adorei o concerto da orquestra.", ["concert"]),
    ("Há um concerto na praça esta noite.", ["concert"]),
    ("Eu concerto a data com o cliente.", ["arrange"]),
    ("Eu concerto os detalhes com a equipa.", ["arrange"]),
    ("Eu concerto o preço com o fornecedor.", ["arrange"]),
    ("Eu concerto a reunião com o diretor.", ["arrange"]),
    ("Eu concerto-o com o diretor amanhã.", ["arrange"]),
    ("Eu concerto as condições da entrega.", ["arrange"]),
    ("Qual é o seu endereço de email?", ["address"]),
    ("Confirme o endereço de entrega.", ["address"]),
    ("O endereço da loja está no site.", ["address"]),
    ("Escreva o endereço no envelope.", ["address"]),
    ("Mudei o endereço no mês passado.", ["address"]),
    ("O endereço está incorreto.", ["address"]),
    ("Eu endereço a carta ao diretor.", ["direct"]),
    ("Eu endereço o pedido à direção.", ["direct"]),
    ("Eu endereço o envelope ao cliente.", ["direct"]),
    ("Eu endereço a encomenda à loja.", ["direct"]),
    ("Eu endereço-lhe a carta amanhã.", ["direct"]),
    ("Eu endereço o convite aos sócios.", ["direct"]),
    ("Guarda o segredo.", ["secret"]),
    ("O segredo do sucesso é o trabalho.", ["secret"]),
    ("Ela contou-me um segredo.", ["secret"]),
    ("O segredo da receita é a paciência.", ["secret"]),
    ("Foi um segredo bem guardado.", ["secret"]),
    ("Eu segredo-lhe a resposta ao ouvido.", ["whisper"]),
    ("Eu segredo-te o nome.", ["whisper"]),
    ("Eu segredo-lhe o plano.", ["whisper"]),
    ("Eu segredo-lhe o caminho.", ["whisper"]),
    ("Eu segredo-lhe a palavra.", ["whisper"]),
    ("Eu segredo-vos a notícia.", ["whisper"]),
    ("Confesso que não sabia.", ["confess"]),
    ("Eu confesso tudo.", ["confess"]),
    ("Eu confesso o engano ao diretor.", ["confess"]),
    ("Confesso que me enganei.", ["confess"]),
    ("Confesso a minha culpa.", ["confess"]),
    ("Eu confesso que gostei.", ["confess"]),
    ("É um admirador confesso do clube.", ["confessed"]),
    ("O réu confesso foi condenado.", ["confessed"]),
    ("Era um culpado confesso.", ["confessed"]),
    ("Ele é um fã confesso do filme.", ["confessed"]),
    ("O assassino confesso entregou-se.", ["confessed"]),
    ("É um fumador confesso.", ["confessed"]),
    ("Ontem demos um passeio pela cidade.", ["gave"]),
    ("Já demos a resposta ao cliente.", ["gave"]),
    ("Nós demos tudo.", ["gave"]),
    ("Ontem demos uma festa em casa.", ["gave"]),
    ("Nós demos o recado à Ana.", ["gave"]),
    ("Na semana passada demos um prémio ao aluno.", ["gave"]),
    ("É preciso que demos o exemplo.", ["give_subj"]),
    ("Talvez demos uma festa no sábado.", ["give_subj"]),
    ("Ele quer que demos mais atenção ao cliente.", ["give_subj"]),
    ("Embora demos tudo, perdemos a final.", ["give_subj"]),
    ("Ela espera que nós demos uma resposta rápida.", ["give_subj"]),
    ("Peço que demos o contributo.", ["give_subj"]),
    ("Para que demos o exemplo, vamos agir.", ["give_subj"]),
    ("Disse que demos o exemplo.", ["gave"]),
    # a bare noun at the start of a sentence or a clause stays the noun
    ("Concerto esgotado.", ["concert"]),
    ("Concerto começa às nove.", ["concert"]),
    ("Concerto para piano e orquestra.", ["concert"]),
    ("Controlo de qualidade é essencial.", ["control"]),
    ("Controlo parental está ativo.", ["control"]),
    ("Controlo remoto avariado.", ["control"]),
    ("Reembolso garantido.", ["refund"]),
    ("Reembolso aprovado pela empresa.", ["refund"]),
    ("Reembolso parcial disponível.", ["refund"]),
    ("Reembolso total ou parcial?", ["refund"]),
    ("Endereço incorreto.", ["address"]),
    ("Endereço fiscal obrigatório.", ["address"]),
    ("Endereço atualizado com sucesso.", ["address"]),
    ("Endereço completo, por favor.", ["address"]),
    ("Endereço errado atrasa entrega.", ["address"]),
    ("Endereço IP bloqueado.", ["address"]),
    ("Segredo bem guardado.", ["secret"]),
    ("Segredo profissional obrigatório.", ["secret"]),
    ("Segredo revelado hoje.", ["secret"]),
    ("É segredo meu.", ["secret"]),
    ("Não há segredo nenhum.", ["secret"]),
    ("Não há segredo nenhum nesta receita.", ["secret"]),
    # an interjection, a comma or a dash before the noun is no cue
    ("Não, concerto não houve.", ["concert"]),
    ("Não, segredo nenhum.", ["secret"]),
    ("Não, reembolso só amanhã.", ["refund"]),
    ("Não, controlo não tenho.", ["control"]),
    ("Contou tudo, segredo a segredo, à mãe.", ["secret", "secret"]),
    ("Ah, segredo, isso é comigo.", ["secret"]),
    ("Sim, concerto não houve.", ["concert"]),
    ("Pois, reembolso só amanhã.", ["refund"]),
    ("Veja, endereço nenhum.", ["address"]),
    ("Enfim, controlo total ou parcial?", ["control"]),
    ("Bem, segredo nenhum.", ["secret"]),
    ("Não — segredo nenhum.", ["secret"]),
    ("Não – reembolso só amanhã.", ["refund"]),
    ("Não — endereço nenhum.", ["address"]),
    ("Não — concerto nenhum.", ["concert"]),
    ("Não — controlo nenhum.", ["control"]),
    # the verb after a comma clause keeps its cue
    ("Eu não controlo nada.", ["oversee"]),
    ("Não controlo isso.", ["oversee"]),
    ("Quando chego, controlo a temperatura.", ["oversee"]),
    ("Senhor, endereço o pedido ao cliente.", ["direct"]),
    # a quote or a bracket after não, and a bare a after an adverb comma, are no cue
    ("Bem, controlo a dois não é nada.", ["control"]),
    ("Ora, controlo a lápis não serve.", ["control"]),
    ("Depois, controlo a mais não houve.", ["control"]),
    ("Sim, controlo a horas é raro.", ["control"]),
    ("Ao fim, controlo a música começou.", ["control"]),
    ("Bem, reembolso a dois não é nada.", ["refund"]),
    ("Ora, reembolso a lápis não serve.", ["refund"]),
    ("Depois, reembolso a mais não houve.", ["refund"]),
    ("Sim, reembolso a horas é raro.", ["refund"]),
    ("Ao fim, reembolso a música começou.", ["refund"]),
    ("Bem, concerto a dois não é nada.", ["concert"]),
    ("Ora, concerto a lápis não serve.", ["concert"]),
    ("Depois, concerto a mais não houve.", ["concert"]),
    ("Sim, concerto a horas é raro.", ["concert"]),
    ("Ao fim, concerto a música começou.", ["concert"]),
    ("Bem, endereço a dois não é nada.", ["address"]),
    ("Ora, endereço a lápis não serve.", ["address"]),
    ("Depois, endereço a mais não houve.", ["address"]),
    ("Sim, endereço a horas é raro.", ["address"]),
    ("Ao fim, endereço a música começou.", ["address"]),
    ("Bem, segredo a dois não é nada.", ["secret"]),
    ("Ora, segredo a lápis não serve.", ["secret"]),
    ("Depois, segredo a mais não houve.", ["secret"]),
    ("Sim, segredo a horas é raro.", ["secret"]),
    ("Ao fim, segredo a música começou.", ["secret"]),
    ("Não controlo nada.", ["oversee"]),
    ("Eu não endereço cartas.", ["direct"]),
    ("Não concerto sapatos.", ["arrange"]),
    ("Não segredo nada a ninguém.", ["whisper"]),
    ("Não reembolso ninguém.", ["reimburse"]),
    ("Hoje, controlo o acesso.", ["oversee"]),
    ("Quando posso, endereço a carta.", ["direct"]),
    ("Quando chego, controlo a temperatura.", ["oversee"]),
    ("Sempre que posso, concerto a guitarra.", ["arrange"]),
    # a subordinator with no finite verb in its clause makes "a" a preposition
    ("Mal por mal, controlo a mais não faz falta.", ["control"]),
    ("Porque sim, segredo a sete chaves.", ["secret"]),
    ("Que pena, concerto a meio foi cancelado.", ["concert"]),
    ("Embora cansado, concerto a solo não dou.", ["concert"]),
    ("Porque sim, endereço a lápis não serve.", ["address"]),
    ("Que pena, reembolso a meio não houve.", ["refund"]),
    ("Mal por mal, segredo a dois não existe.", ["secret"]),
    ("Embora cansado, controlo a meio não houve.", ["control"]),
    # the verb needs a cue: eu, não, nunca, an enclitic
    ("Eu controlo a máquina.", ["oversee"]),
    ("Eu reembolso o cliente amanhã.", ["reimburse"]),
    ("Eu concerto o telhado.", ["arrange"]),
    ("Eu endereço a carta.", ["direct"]),
    ("Eu segredo ao ouvido dela.", ["whisper"]),
    ("Não controlo isso.", ["oversee"]),
    ("Eu já endereço a carta.", ["direct"]),
    ("Concerto-o amanhã.", ["arrange"]),
    ("Segredo-lhe a resposta.", ["whisper"]),
    ("Não reembolso o valor.", ["reimburse"]),
    ("Nunca segredo nada.", ["whisper"]),
]
TARGETS = {w for w, _ in MARK}


def _marked(sentence, senses):
    """Return the sentence with the hand-written mark on each target word."""
    queue = list(senses)

    def swap(m):
        word = m.group(0)
        if word.lower() not in TARGETS:
            return word
        mark = MARK[(word.lower(), queue.pop(0))]
        return mark[0].upper() + mark[1:] if word[0].isupper() else mark
    return re.sub(r"\w+", swap, sentence)


@pytest.mark.parametrize("sentence, senses", CASES)
def test_sense_of_each_occurrence(sentence, senses):
    words = tokenize(sentence)
    found = [guess_sense(words, i) for i, w in enumerate(words) if w.strip(".,!?") in TARGETS]
    assert found == senses


@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
@pytest.mark.parametrize("sentence, senses", CASES)
def test_marked_sentence(sentence, senses, lang):
    expected = _marked(sentence, senses)
    if lang == "pt-BR":
        expected = expected.replace("démos", "dêmos")
    assert add_extra_diacritics(sentence, lang=lang) == expected

