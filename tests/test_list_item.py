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
    ("Até terça, renovo o contrato.", "renovo", "renew"),
    ("Depois do jantar, gosto muito de ler.", "gosto", "like"),
    ("Desta vez, atropelo-te.", "atropelo", "run_over"),
    ("Ela tem sede e bebe água.", "sede", "thirst"),
    ("O robô vai entrar e colher amostras, assim como fazer análises.", "colher", "harvest"),
])
def test_verb_or_minority_reading_keeps_its_cue(sentence, word, expected):
    assert _sense(sentence, word) == expected
