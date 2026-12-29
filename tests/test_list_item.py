"""A homograph inside a list or a fixed frame keeps its dominant reading (#131, #113).

The sentences come from the wild set (TigreGotico/bifonia-pt-homographs-wild).
"""
import pytest

from bifonia import guess_sense, tokenize


def _sense(sentence, word):
    words = tokenize(sentence)
    idx = next(i for i, w in enumerate(words) if w.strip(".,;:!?") == word)
    return guess_sense(words, idx)


@pytest.mark.parametrize("sentence, word, expected", [
    ("Os cinco sabores específicos recebidos pelos receptores de sabor são "
     "salgado, doce, amargo, azedo e umami.", "azedo", "sour"),
    ("Andando sempre sujo e desarrumado, Julião era invejoso e azedo.", "azedo", "sour"),
    ("A dama, torre e o peão são especificados pelo nome nestes casos.", "torre", "tower"),
    ("As definições para o termo referem-se variavelmente a antipatia, desprezo, "
     "preconceito, aversão e medo irracional.", "desprezo", "contempt"),
    ("Sua determinação, zelo apostólico, plena convicção e fé em defesa da doutrina "
     "de Cristo, culminou em seu martírio.", "zelo", "zeal"),
    ("Os municípios em geral têm como sede a cidade.", "sede", "seat"),
    ("O clube desportivo AFC Ajax tem como sede e estádio na cidade.", "sede", "seat"),
])
def test_dominant_reading_in_list_or_frame(sentence, word, expected):
    assert _sense(sentence, word) == expected


@pytest.mark.parametrize("sentence, word, expected", [
    ("Até ao fim do mês, renovo o seguro do carro.", "renovo", "renew"),
    ("Depois do jantar, gosto muito de ler.", "gosto", "like"),
    ("Se ele voltar, atropelo o muro com o tractor.", "atropelo", "run_over"),
    ("Ela tem sede e bebe água.", "sede", "thirst"),
    ("O robô vai entrar e colher amostras, assim como fazer análises.", "colher", "harvest"),
])
def test_verb_or_minority_reading_keeps_its_cue(sentence, word, expected):
    assert _sense(sentence, word) == expected


@pytest.mark.parametrize("sentence, word, expected", [
    ("Eu chego, olho e saio.", "olho", "look"),
    ("Chego, olho e vou-me embora.", "olho", "look"),
    ("Eu sento, olho e espero.", "olho", "look"),
    ("Eu acordo, almoço e jogo.", "almoço", "dine"),
    ("Eu acordo, almoço e saio.", "almoço", "dine"),
    ("Levanto-me, visto-me, almoço e saio.", "almoço", "dine"),
    ("Tomo o pequeno-almoço, almoço e janto em casa.", "almoço", "dine"),
    ("Eu olho, gosto e compro.", "gosto", "like"),
    ("Eu provo, gosto, e compro.", "gosto", "like"),
    ("Leio, gosto e recomendo.", "gosto", "like"),
    ("Provo, gosto e repito.", "gosto", "like"),
    ("Eu planto, rego e colho.", "rego", "water"),
    ("Eu acordo, governo e descanso.", "governo", "govern"),
    ("Eu peço, rogo e imploro.", "rogo", "beg"),
    ("Depois, almoço e saio.", "almoço", "dine"),
    ("Ao domingo acordo tarde, almoço e durmo.", "almoço", "dine"),
    ("Se puder, almoço e volto.", "almoço", "dine"),
    ("Amanhã acordo cedo, almoço e parto.", "almoço", "dine"),
    ("Hoje provo, gosto e compro.", "gosto", "like"),
    ("Ainda assim, provo, gosto e repito.", "gosto", "like"),
    ("Nesse caso, peço, rogo e imploro.", "rogo", "beg"),
    ("Lá chego, olho e decido.", "olho", "look"),
])
def test_list_of_1sg_verbs_keeps_the_verb(sentence, word, expected):
    assert _sense(sentence, word) == expected


@pytest.mark.parametrize("sentence, word, expected", [
    ("Eu solto o cão.", "solto", "release"),
    ("Eu colmo o telhado.", "colmo", "thatch"),
    ("Eu gosto de vocês.", "gosto", "like"),
    ("Eu olho para vocês.", "olho", "look"),
    ("Eu acordo cedo.", "acordo", "wake"),
    ("Eu jogo à bola.", "jogo", "play"),
    ("Eu almoço às duas.", "almoço", "dine"),
    ("Eu governo o país.", "governo", "govern"),
    ("Eu rego as flores.", "rego", "water"),
    ("Eu choro muito.", "choro", "weep"),
    ("Eu troco de roupa.", "troco", "exchange"),
    ("Eu desprezo isso.", "desprezo", "despise"),
    ("Eu toco piano.", "toco", "play"),
    ("Eu posto fotos.", "posto", "post"),
    ("Eu conforto-a.", "conforto", "soothe"),
    ("Tu soltas e eu solto.", "solto", "release"),
    ("Ele disse que eu solto o cão.", "solto", "release"),
    ("Não, eu jogo.", "jogo", "play"),
    ("Eu também almoço cá.", "almoço", "dine"),
    ("Eu não gosto.", "gosto", "like"),
])
def test_pronoun_and_1sg_verb_keeps_the_verb(sentence, word, expected):
    """Guard rows: they pass on dev 83a3751 too and must not change."""
    assert _sense(sentence, word) == expected
