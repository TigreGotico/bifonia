"""logo, meta (metas) and percebe (percebes).

The sense of each sentence comes from its meaning and is written here before the code is run.
Marks: acute = open vowel, circumflex = closed vowel. The pt-PT and pt-BR columns differ only
for the logotype, which is open in Portugal and closed in Brazil (Aulete Digital, en.wiktionary).
"""
import re

import pytest

from bifonia import add_extra_diacritics, guess_pos, guess_sense, tokenize

SOON, LOGOTYPE = "soon", "logotype"
GOAL, PUT = "goal", "put_subj"
PERCEIVE, BARNACLE = "perceive", "barnacle"

# word, sentence, sense of the target
CASES = [
    # logo: adverb or conjunction
    ("logo", "Vou logo para casa.", SOON),
    ("logo", "Penso, logo existo.", SOON),
    ("logo", "Até logo!", SOON),
    ("logo", "Logo o João chegou ao escritório.", SOON),
    ("logo", "Logo a Maria abriu a porta.", SOON),
    ("logo", "E logo o ministro respondeu.", SOON),
    ("logo", "Eu acordo logo que o sol nasce.", SOON),
    ("logo", "Saímos logo depois do jantar.", SOON),
    ("logo", "Desde logo ficou claro o problema.", SOON),
    ("logo", "Vemo-nos logo mais.", SOON),
    ("logo", "Tão logo chegue, ligue-me.", SOON),
    ("logo", "A entrega fica para logo.", SOON),
    ("logo", "Logo, não há razão para esperar.", SOON),
    ("logo", "Ela respondeu logo.", SOON),
    ("logo", "Ao ouvir esta música, fico logo animado.", SOON),
    # logo: the clipping of logotipo
    ("logo", "O logo da empresa é azul.", LOGOTYPE),
    ("logo", "Gostei do nosso logo.", LOGOTYPE),
    ("logo", "Mudámos o logo do site.", LOGOTYPE),
    ("logo", "Ela desenhou o logo da marca.", LOGOTYPE),
    ("logo", "O cliente quer criar um logo simples.", LOGOTYPE),
    ("logo", "Colei o logo no cartaz.", LOGOTYPE),
    ("logo", "No logo aparece uma folha verde.", LOGOTYPE),
    ("logo", "Este logo é demasiado grande.", LOGOTYPE),
    ("logo", "Trocaram o seu logo antigo.", LOGOTYPE),
    ("logo", "Gosto do novo logo.", LOGOTYPE),
    ("logo", "Enviei o logo da escola.", LOGOTYPE),
    # meta: goal
    ("meta", "A meta do governo é baixar os juros.", GOAL),
    ("meta", "O atleta cruzou a meta em primeiro lugar.", GOAL),
    ("meta", "Cumprimos a meta de vendas.", GOAL),
    ("meta", "Temos uma meta ambiciosa para este ano.", GOAL),
    ("meta", "Que meta ambiciosa!", GOAL),
    ("meta", "A meta, porém, ficou longe.", GOAL),
    ("meta", "Ninguém atingiu a meta.", GOAL),
    ("meta", "Ele definiu uma meta para a semana.", GOAL),
    ("meta", "A meta de peso foi alcançada.", GOAL),
    ("meta", "O guarda-redes defendeu a meta.", GOAL),
    ("meta", "Meta alcançada.", GOAL),
    ("meta", "Essa meta é difícil.", GOAL),
    ("meta", "O corredor viu a meta ao fundo.", GOAL),
    # meta: present subjunctive or formal imperative of meter
    ("meta", "Não meta a mão aí.", PUT),
    ("meta", "Quero que ele meta a chave na porta.", PUT),
    ("meta", "Para que eu meta o carro na garagem, abra o portão.", PUT),
    ("meta", "Talvez meta o dinheiro no banco.", PUT),
    ("meta", "Embora ele meta medo, é simpático.", PUT),
    ("meta", "Meta-se na sua vida.", PUT),
    ("meta", "Espero que ela se meta nisso.", PUT),
    ("meta", "Meta o dedo na água.", PUT),
    ("meta", "Quero que você meta os livros na caixa.", PUT),
    ("meta", "Que não meta o nariz onde não é chamado.", PUT),
    ("meta", "Caso meta a pata na poça, limpe-a.", PUT),
    ("meta", "Não quero que a Rita me meta em problemas.", PUT),
    # metas
    ("metas", "As metas da empresa são claras.", GOAL),
    ("metas", "Cumprimos todas as metas do ano.", GOAL),
    ("metas", "Fixámos duas metas para o trimestre.", GOAL),
    ("metas", "Metas ambiciosas exigem tempo.", GOAL),
    ("metas", "Quero que tu metas a mão no bolso.", PUT),
    ("metas", "Não te metas nisso.", PUT),
    ("metas", "Não metas a mão aí.", PUT),
    ("metas", "Espero que não metas o pé na poça.", PUT),
    # percebe: verb
    ("percebe", "Ele percebe tudo o que dizemos.", PERCEIVE),
    ("percebe", "Quem percebe de vinhos escolhe bem.", PERCEIVE),
    ("percebe", "A Ana já percebe o problema.", PERCEIVE),
    ("percebe", "Percebe-se que está cansado.", PERCEIVE),
    ("percebe", "Ele não percebe a pergunta.", PERCEIVE),
    ("percebe", "Ela percebe de eletrónica.", PERCEIVE),
    ("percebe", "Ninguém percebe o que ele quer.", PERCEIVE),
    ("percebe", "Se percebe o erro, corrige-o.", PERCEIVE),
    ("percebe", "O professor percebe quando mentem.", PERCEIVE),
    ("percebe", "Ele o percebe melhor do que eu.", PERCEIVE),
    ("percebe", "O cão percebe o perigo.", PERCEIVE),
    ("percebe", "Percebe, mas finge que não.", PERCEIVE),
    # percebe: goose barnacle
    ("percebe", "O percebe é um marisco caro.", BARNACLE),
    ("percebe", "Comi percebe na marisqueira.", BARNACLE),
    ("percebe", "Um percebe fresco custa pouco.", BARNACLE),
    ("percebe", "A sopa de percebe estava ótima.", BARNACLE),
    ("percebe", "Pedi percebe cozido.", BARNACLE),
    ("percebe", "O sabor do percebe lembra o mar.", BARNACLE),
    ("percebe", "Apanharam percebe nas rochas.", BARNACLE),
    ("percebe", "Pesquei um percebe enorme.", BARNACLE),
    ("percebe", "Ele quer comer o percebe.", BARNACLE),
        ("percebe", "O percebe cresce nas rochas.", BARNACLE),
    ("percebe", "Provei um percebe grelhado.", BARNACLE),
    # percebes
    ("percebes", "Tu percebes tudo.", PERCEIVE),
    ("percebes", "Percebes?", PERCEIVE),
    ("percebes", "Não percebes a diferença.", PERCEIVE),
    ("percebes", "Tu já percebes o jogo.", PERCEIVE),
    ("percebes", "Se percebes o motor, ajuda-me.", PERCEIVE),
    ("percebes", "Espero que percebes isto.", PERCEIVE),
    ("percebes", "Os percebes são caros.", BARNACLE),
    ("percebes", "Comi percebes ontem.", BARNACLE),
    ("percebes", "Um prato de percebes, por favor.", BARNACLE),
    ("percebes", "Um quilo de percebes custa muito.", BARNACLE),
        ("percebes", "Pedimos uns percebes e vinho.", BARNACLE),
    ("percebes", "Percebes cozidos com sal.", BARNACLE),
    ("percebes", "Dois percebes chegam.", BARNACLE),
    ("percebes", "Ela vai colher percebes nas rochas.", BARNACLE),
    ("percebes", "O tio ensinou-me a fazer percebes na praia.", BARNACLE),
    # que and a verb of wish or order, clause-initial imperative, goal traps
    ("meta", "Espero que meta juízo.", PUT),
    ("meta", "Quero que meta o carro na garagem.", PUT),
    ("meta", "Peço que meta a mão no bolso.", PUT),
    ("meta", "Disse-lhe que meta a chave na porta.", PUT),
    ("meta", "Convém que meta o casaco na mala.", PUT),
    ("meta", "Meta isso na cabeça.", PUT),
    ("meta", "Meta tudo no saco.", PUT),
    ("meta", "Meta aí o dedo.", PUT),
    ("meta", "Olhe, meta o casaco no cabide.", PUT),
    ("meta", "Meta ambiciosa.", GOAL),
    ("meta", "Meta de vendas.", GOAL),
    ("meta", "Que meta tão difícil!", GOAL),
    ("meta", "Mas que meta tão difícil!", GOAL),
    ("meta", "Não sei que meta atingir.", GOAL),
    ("meta", "Sei que a meta é difícil.", GOAL),
    ("meta", "Sei que essa meta é difícil.", GOAL),
    ("meta", "Sei que nossa meta é difícil.", GOAL),
    ("meta", "Ela percebeu que meta alcançada é só o princípio.", GOAL),
    ("metas", "Peço que metas isso aí.", PUT),
    ("metas", "Quero que metas juízo.", PUT),
    ("metas", "Metas isso aí no bolso.", PUT),
    ("metas", "Sabe que metas definir.", GOAL),
                ("logo", "Vou logo e volto já.", SOON),
                    ("percebe", "Ele disse que o percebe.", PERCEIVE),
    ("percebe", "Quem visita o museu percebe logo a história.", PERCEIVE),
    # a rare sense needs a frame that the common sense cannot have (reviewer probes, then own sentences)
    ("logo", "Ficou logo moderno.", SOON),
    ("logo", "O site ficou logo reconhecível.", SOON),
    ("logo", "Tornou-se logo polémico.", SOON),
    ("logo", "Parece logo premium.", SOON),
    ("logo", "Ficou logo torto.", SOON),
    ("logo", "Pareceu logo minimalista.", SOON),
    ("logo", "O texto ficou logo sóbrio.", SOON),
    ("logo", "Primeiro o nome, logo o slogan.", SOON),
    ("logo", "Escolhemos as fontes e logo a seguir as cores.", SOON),
    ("logo", "Definimos as cores, logo depois o resto.", SOON),
    ("logo", "Escolhe a cor e logo vês.", SOON),
    ("logo", "Ficou logo azul.", SOON),
    ("logo", "Parece logo novo.", SOON),
    ("logo", "Primeiro as cores, logo as fontes.", SOON),
    ("logo", "O logo moderno agradou a todos.", LOGOTYPE),
    ("percebe", "Quem vende percebe o mercado.", PERCEIVE),
    ("percebe", "Quem compra percebe a diferença.", PERCEIVE),
    ("percebe", "Quem traz percebe logo.", PERCEIVE),
    ("percebe", "Só quem vende percebe.", PERCEIVE),
    ("percebe", "Quem tira percebe o jeito.", PERCEIVE),
    ("percebe", "Quem captura percebe o risco.", PERCEIVE),
    ("percebe", "Ele percebe enorme diferença.", PERCEIVE),
    ("percebe", "O cliente que compra percebe tudo.", PERCEIVE),
    ("percebe", "Quem arranca percebe a força.", PERCEIVE),
    ("percebe", "Ele percebe vivo o perigo.", PERCEIVE),
    ("percebe", "Quem o vende percebe do assunto.", PERCEIVE),
    ("percebe", "Quem come percebe a diferença.", PERCEIVE),
    ("percebe", "Quem apanha percebe o truque.", PERCEIVE),
    ("percebe", "Quem cozinha percebe de comida.", PERCEIVE),
    ("percebe", "Ele percebe fresco o ar da manhã.", PERCEIVE),
    ("percebe", "Quem pesca percebe do mar.", PERCEIVE),
    ("percebe", "Quem come percebe o sabor do mar.", PERCEIVE),
    ("percebe", "Quem come percebe tudo.", PERCEIVE),
    ("percebe", "Quem cozinha percebe que falta sal.", PERCEIVE),
    ("percebe", "Comi percebe na praia.", BARNACLE),
    ("percebe", "Os turistas comem percebe.", BARNACLE),
    ("percebe", "Ela cozinha percebe fresco.", BARNACLE),
    ("percebes", "Quem vende percebes sabe o preço.", BARNACLE),
    ("percebes", "Comprei percebes ontem.", BARNACLE),
    ("meta", "É importante que meta e prazo estejam claros.", GOAL),
    ("meta", "Espero que meta e orçamento batam certo.", GOAL),
    ("meta", "Convém que meta e resultados coincidam.", GOAL),
    ("metas", "É preciso que metas claras sejam definidas.", GOAL),
    ("metas", "Peço que metas e prazos sejam cumpridos.", GOAL),
    ("metas", "O chefe quer que metas sejam batidas.", GOAL),
    ("metas", "É necessário que metas realistas existam.", GOAL),
    ("metas", "Exijo que metas sejam publicadas.", GOAL),
    ("metas", "Desejo que metas ambiciosas se cumpram.", GOAL),
    ("meta", "Meta aqui é coisa séria.", GOAL),
    ("metas", "Metas aí são para cumprir.", GOAL),
    ("metas", "Metas, isso é que importa.", GOAL),
    ("meta", "Desejo que meta ambiciosa seja cumprida.", GOAL),
    ("meta", "É melhor que meta de vendas seja revista.", GOAL),
    ("metas", "Peço que metas de vendas sejam revistas.", GOAL),
    ("meta", "Quero que meta alta seja fixada.", GOAL),
    ("meta", "Espero que meta clara e prazo curto sejam fixados.", GOAL),
    ("meta", "Espero que meta juízo.", PUT),
    ("meta", "Quero que meta o carro na garagem.", PUT),
    ("meta", "Meta isso na cabeça.", PUT),
    ("meta", "Meta tudo no saco.", PUT),
    ("meta", "Meta aí o dedo.", PUT),
    ("meta", "Peço que meta a chave na porta.", PUT),
    ("meta", "É melhor que meta o casaco.", PUT),
    ("meta", "Disse-lhe que meta a carta.", PUT),
    ("meta", "Quero que meta a mão no bolso.", PUT),
    ("meta", "Peço que meta isso na gaveta.", PUT),
    ("meta", "Disse que meta a atingir é a de vendas.", GOAL),
    ("percebe", "Quem come percebe.", PERCEIVE),
    ("percebe", "Quem apanha percebe, quem não apanha não.", PERCEIVE),
    ("percebe", "Quem come percebe na hora a diferença.", PERCEIVE),
    ("percebe", "Só quem cozinha percebe.", PERCEIVE),
    ("percebe", "Quem não come percebe.", PERCEIVE),
    ("percebe", "Quem o vende percebe.", PERCEIVE),
    ("percebe", "Ele come e percebe na boca o sal.", PERCEIVE),
    ("percebes", "Tu que vendes percebes disto.", PERCEIVE),
    ("percebe", "Comi percebe na praia.", BARNACLE),
    ("metas", "É preciso que metas para o ano sejam fixadas.", GOAL),
    ("metas", "Exijo que metas em atraso sejam revistas.", GOAL),
    ("metas", "Peço que metas a cumprir sejam claras.", GOAL),
    ("metas", "Convém que metas por equipa sejam públicas.", GOAL),
    ("meta", "Espero que meta com prazo seja regra.", GOAL),
    ("meta", "Quero que meta por meta se cumpra.", GOAL),
    ("meta", "Peço que meta a atingir seja clara.", GOAL),
    ("meta", "Quero que meta a mão no bolso.", PUT),
    ("logo", "O outro logo respondeu.", SOON),
    ("logo", "O velho logo adormeceu.", SOON),
    ("logo", "O mais novo logo percebeu.", SOON),
    ("logo", "Este logo respondeu.", SOON),
    ("logo", "Esse logo desistiu.", SOON),
    ("logo", "Aquele logo se cansou.", SOON),
    ("logo", "Um logo percebeu, o outro não.", SOON),
    ("logo", "A outra logo respondeu.", SOON),
    ("logo", "A minha logo chega.", SOON),
    ("logo", "O meu logo vem.", SOON),
    ("logo", "Esta logo passa.", SOON),
    ("logo", "Uma logo desistiu.", SOON),
    ("logo", "O seu logo chega, senhor.", SOON),
    ("logo", "A sua logo fica pronta.", SOON),
    ("logo", "O nosso logo arranca.", SOON),
    ("logo", "Quem o logo vê não esquece.", SOON),
    ("logo", "A logo da empresa mudou.", LOGOTYPE),
    ("logo", "Gostei da logo nova.", LOGOTYPE),
    ("logo", "Criei um logo para a loja.", LOGOTYPE),
    ("logo", "O logo mudou.", LOGOTYPE),
    ("logo", "Liguei ao outro logo depois.", SOON),
    ("logo", "Dá isso ao novo logo que chegue.", SOON),
    ("logo", "Disse ao outro logo de seguida.", SOON),
    ("logo", "Ajudei um logo a seguir.", SOON),
    ("logo", "Vi este logo de manhã.", SOON),
    ("logo", "Falei com aquele logo após a reunião.", SOON),
    ("logo", "Respondi ao meu logo cedo.", SOON),
    ("logo", "Atendo este logo em seguida.", SOON),
    ("logo", "Este logo de manhã estava cá.", SOON),
    ("logo", "Precisamos de um logo.", LOGOTYPE),
    ("logo", "Fizeram um logo de três cores.", LOGOTYPE),
    ("logo", "Queremos um logo que chame a atenção.", LOGOTYPE),
    ("logo", "Aprovaram o nosso logo ontem.", LOGOTYPE),
    ("logo", "Mostrei o meu logo ao cliente.", LOGOTYPE),
    ("logo", "Gostei deste logo.", LOGOTYPE),
    ("logo", "O novo logo da marca é azul.", LOGOTYPE),
    ("logo", "O novo logo é azul.", LOGOTYPE),
    ("logo", "Desenhei o logo.", LOGOTYPE),
    ("logo", "Mudaram o logo ontem.", LOGOTYPE),
    ("logo", "Trocaram a logo do site.", LOGOTYPE),
    ("logo", "Prefiro este logo.", LOGOTYPE),
    ("percebe", "Quem cozinha percebe de marisco.", PERCEIVE),
    ("percebe", "Quem prova percebe a diferença.", PERCEIVE),
    ("percebe", "O cozinheiro que apanha percebe o mar.", PERCEIVE),
    ("percebe", "Quem lhe vende percebe o mercado.", PERCEIVE),
    ("percebe", "Ele come, percebe e cala.", PERCEIVE),
    ("percebe", "Quem já come percebe o sabor.", PERCEIVE),
    ("percebe", "Hoje comemos percebe na esplanada.", BARNACLE),
    ("percebe", "Ela apanhou percebe no rochedo.", BARNACLE),
    ("percebe", "Gosto de comer percebe cozido.", BARNACLE),
    ("percebe", "Ontem comeu percebe em Peniche.", BARNACLE),
    ("meta", "Quero que meta o dinheiro no cofre.", PUT),
    ("meta", "Espero que meta juízo na cabeça.", PUT),
    ("meta", "Peço que meta as mãos nos bolsos.", PUT),
    ("meta", "Meta tudo isso no armário.", PUT),
    ("meta", "Quero que meta o seu nome.", PUT),
    ("metas", "Espero que metas e prazos sejam claros.", GOAL),
    ("metas", "Exijo que metas sem prazo sejam revistas.", GOAL),
    ("meta", "Convém que meta a cumprir seja pública.", GOAL),
    ("meta", "Quero que meta com custos seja revista.", GOAL),
    ("meta", "Espero que meta de vendas seja revista.", GOAL),
    ("logo", "O mesmo logo respondeu.", SOON),
    ("logo", "Aquela logo percebeu.", SOON),
    ("logo", "O teu logo vem.", SOON),
    ("logo", "A velha logo adormeceu.", SOON),
    ("logo", "Ele disse que o novo logo vem.", SOON),
    ("logo", "Quando este logo passar, saímos.", SOON),
    ("logo", "Adorei o logo da loja.", LOGOTYPE),
    ("logo", "Gosto muito deste logo.", LOGOTYPE),
    ("logo", "Pedi um logo para o clube.", LOGOTYPE),
    ("logo", "Quero que mudes o logo novo.", LOGOTYPE),
]

HEIGHT = {"logo": ("ó", "ô"), "meta": ("é", "ê"), "percebe": ("é", "ê")}
OPEN_SENSES = {SOON, GOAL, PERCEIVE}


def target(word, sentence):
    return [i for i, t in enumerate(tokenize(sentence)) if t.strip(".,;:!?") == word][0]


@pytest.mark.parametrize("word,sentence,sense", CASES)
def test_guess_sense(word, sentence, sense):
    assert guess_sense(tokenize(sentence), target(word, sentence)) == sense


def expected_form(word, sense, lang):
    stem = word.removesuffix("s") if word in ("metas", "percebes") else word
    plural = "s" if stem != word else ""
    close = sense not in OPEN_SENSES
    if stem == "logo" and sense == LOGOTYPE and lang == "pt-PT":
        close = False
    vowel = HEIGHT[stem][1 if close else 0]
    return {"logo": f"l{vowel}go", "meta": f"m{vowel}ta" + plural,
            "percebe": f"perc{vowel}be" + plural}[stem]


@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
@pytest.mark.parametrize("word,sentence,sense", CASES)
def test_marks(word, sentence, sense, lang):
    out = add_extra_diacritics(sentence, lang)
    assert expected_form(word, sense, lang) in re.findall(r"\w+", out.lower())


def test_logo_pt_br_noun_is_closed_and_pt_pt_open():
    assert add_extra_diacritics("O logo da empresa é azul.", "pt-BR") == "O lôgo da empresa é azul."
    assert add_extra_diacritics("O logo da empresa é azul.", "pt-PT") == "O lógo da empresa é azul."
    assert add_extra_diacritics("Vou logo para casa.", "pt-BR") == "Vou lógo para casa."


def test_meta_prefix_is_not_marked():
    assert add_extra_diacritics("A meta-análise saiu ontem.") == "A meta-análise saiu ontem."
    assert add_extra_diacritics("A meta-análise saiu ontem.", "pt-BR") == "A meta-análise saiu ontem."
    assert add_extra_diacritics("Meta-se na sua vida.") == "Mêta-se na sua vida."


def test_guess_pos_follows_the_sense():
    for sentence, word, pos in [("Vou logo para casa.", "logo", "ADV"), ("O logo da empresa é azul.", "logo", "NOUN"),
                                ("A meta do governo.", "meta", "NOUN"), ("Não meta a mão aí.", "meta", "VERB"),
                                ("Ele percebe tudo.", "percebe", "VERB"), ("O percebe é caro.", "percebe", "NOUN")]:
        assert guess_pos(tokenize(sentence), target(word, sentence)) == pos


def test_two_occurrences_each_read_their_own_context():
    assert add_extra_diacritics("Logo mudámos o logo da empresa.", "pt-BR") == "Lógo mudámos o lôgo da empresa."
