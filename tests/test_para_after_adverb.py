"""An adverb after a clause-initial verb does not make "para" the verb parar (#108)."""
import pytest

from bifonia import guess_sense, tokenize


@pytest.mark.parametrize("sentence, sense", [
    ("Olho sempre para o horizonte quando estou no mar ou numa montanha.", "purpose"),
    ("Vou sempre para casa.", "purpose"),
    ("Corre constantemente para fora do Sol.", "purpose"),
    ("Ele sempre para o carro aqui.", "stop"),
    ("O comboio sempre para aqui.", "stop"),
    ("Ela nunca para de falar.", "stop"),
    ("Isso não para.", "stop"),
    ("Isto não para o carro.", "stop"),
    ("Ana já para.", "stop"),
    ("Corre, nunca para.", "stop"),
    ("Chove, não para!", "stop"),
    ("Ninguém nunca para aqui.", "stop"),
    ("Nada nunca para aqui.", "stop"),
    ("Alguém sempre para o carro aqui.", "stop"),
    ("Aqui nunca para nenhum autocarro.", "stop"),
    ("Hoje não para o comboio.", "stop"),
    ("Agora já para a cama!", "purpose"),
    ("Amanhã já para Lisboa.", "purpose"),
    ("Agora sempre para a frente.", "purpose"),
    ("Hoje já para a cama.", "purpose"),
    pytest.param("Ana nunca para o carro aqui.", "stop", marks=pytest.mark.xfail(
        strict=True, reason="#115: a bare name before the adverb reads as a clause-initial verb")),
])
def test_para_after_an_adverb(sentence, sense):
    words = tokenize(sentence)
    i = next(k for k, w in enumerate(words) if w.strip(".,;:!?").lower() == "para")
    words[i] = "para"
    assert guess_sense(words, i) == sense
