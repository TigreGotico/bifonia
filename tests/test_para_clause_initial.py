"""A clause-initial "para" is the preposition unless a verb cue follows it."""
import pytest

from bifonia import disambiguate, tokenize

PREP, VERB = "ˈpɐɾɐ", "ˈpaɾɐ"


def _read(sentence):
    words = tokenize(sentence)
    idx = next(i for i, w in enumerate(words) if w.strip(".,;:!?").lower() == "para")
    return disambiguate(words, idx)


@pytest.mark.parametrize("sentence", [
    "Para mais informações, ligue.",
    "Para melhor controlo das alterações realizadas, a data será divulgada.",
    "Para 821 mil pessoas, a vida mudou.",
    "Para já, nada.",
    "para melhor controlo das alterações realizadas",
    "para 821 mil.",
    "Porém, para melhor controlo das alterações, a data será divulgada.",
    "O preço subiu 10%, para 821 mil euros.",
    "Para terminar, um aviso.",
    "Para nós, é igual.",
    "Para a Maria, tudo bem.",
    "Para quem não sabe, eu explico.",
    "Para sempre teu.",
    "Para quando é a entrega?",
    "Para lá de bom.",
    "Para hoje, é tudo.",
    "Para além disso, há mais.",
    "Para clientes novos, há desconto.",
    "Não, para já não.",
])
def test_clause_initial_para_is_the_preposition(sentence):
    assert _read(sentence) == PREP


@pytest.mark.parametrize("sentence", [
    "Para de chorar.",
    "Para com isso!",
    "Para aí!",
    "Para tudo.",
    "Para agora mesmo!",
    "Para imediatamente!",
    "Para e pensa.",
    "Para ou eu grito.",
    "Para por favor.",
    "Para senão cais.",
    "Para quieto!",
    "Ele para sempre aqui.",
    "O carro para.",
    "O autocarro para em frente à escola.",
    "O motor arranca, para, volta a arrancar.",
    "Para o carro!",
    "Para a música!",
    "O comboio para pouco tempo.",
    "A máquina para sozinha.",
    "O coração para durante segundos.",
    "O robot para quando deteta um obstáculo.",
    "A fotocopiadora para sempre que a resma de papel fica vazia.",
])
def test_verb_cue_keeps_parar(sentence):
    assert _read(sentence) == VERB


@pytest.mark.xfail(strict=True, reason="the next word of an order to stop is no verb cue, so the rule reads the preposition")
@pytest.mark.parametrize("sentence", [
    "Para já com isso!",
    "Para isso!",
    "Para lá com isso!",
    "Para logo que puderes.",
])
def test_orders_that_read_the_preposition(sentence):
    assert _read(sentence) == VERB
