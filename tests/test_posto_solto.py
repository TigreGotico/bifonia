"""Closed and open o of "solto" and "posto".

Priberam gives the adjective and participle "solto |ô|" ("que está em
liberdade") and "posto |pô|" ("posto isto, vamos ao trabalho"). After a copula
or a passive auxiliary ("foi solto", "está solto"), or coordinated with a
participle ("foi preso e solto"), "solto" is closed. The concessive "posto que"
and the absolute "posto isto" are closed. The 1sg of soltar ("eu solto") and of
postar ("eu posto fotos") is open.
"""
import unicodedata

import pytest

from bifonia import _strip_edge, add_extra_diacritics, guess_sense, proper_flags, tokenize


def _mark(sentence, word):
    out = unicodedata.normalize("NFC", add_extra_diacritics(sentence, "pt-PT")).lower()
    for vowel in "ôó":
        if word.replace("o", vowel, 1) in out:
            return vowel
    return None


@pytest.mark.parametrize("sentence, word, vowel", [
    ('O preso foi solto ontem.', 'solto', 'ô'),
    ('O cão está solto no quintal.', 'solto', 'ô'),
    ('O ladrão foi preso e solto no mesmo dia.', 'solto', 'ô'),
    ('O suspeito ficou solto por falta de provas.', 'solto', 'ô'),
    ('Se o prisioneiro fosse solto, fugiria.', 'solto', 'ô'),
    ('O cabelo solto fica-lhe bem.', 'solto', 'ô'),
    ('Deixei o cão solto no jardim.', 'solto', 'ô'),
    ('O réu será solto amanhã.', 'solto', 'ô'),
    ('O animal anda solto pela rua.', 'solto', 'ô'),
    ('O parafuso estava solto.', 'solto', 'ô'),
    ('O gado foi detido e solto pelos guardas.', 'solto', 'ô'),
    ('O pássaro foi solto na floresta.', 'solto', 'ô'),
    ('Ele é solto de língua.', 'solto', 'ô'),
    ('O verso solto não rima.', 'solto', 'ô'),
    ('O preso era solto todas as manhãs.', 'solto', 'ô'),
    ('Eu solto o cão todas as manhãs.', 'solto', 'ó'),
    ('Eu solto a corda devagar.', 'solto', 'ó'),
    ('Quando chego a casa, solto o cão.', 'solto', 'ó'),
    ('Solto os pássaros ao amanhecer.', 'solto', 'ó'),
    ('Às vezes eu solto uma gargalhada.', 'solto', 'ó'),
    ('Eu solto sempre o cinto depois do jantar.', 'solto', 'ó'),
    ('Agora solto a mão.', 'solto', 'ó'),
    ('Se me deixares, solto-te já.', 'solto', 'ó'),
    ('Não solto a tua mão.', 'solto', 'ó'),
    ('Eu solto as amarras do barco.', 'solto', 'ó'),
    ('Eu solto o travão e arranco.', 'solto', 'ó'),
    ('Já solto o cão, espera.', 'solto', 'ó'),
    ('Solto-o já!', 'solto', 'ó'),
    ('Eu solto o cabelo à noite.', 'solto', 'ó'),
    ('Eu solto um grito.', 'solto', 'ó'),
    ('Posto isto, vamos ao trabalho.', 'posto', 'ô'),
    ('Posto isso, saímos.', 'posto', 'ô'),
    ('Posto que chova, irei.', 'posto', 'ô'),
    ('A língua é anterior, posto que a escrita veio depois.', 'posto', 'ô'),
    ('O plano foi posto em prática.', 'posto', 'ô'),
    ('A galinha tinha posto um ovo.', 'posto', 'ô'),
    ('Abasteci o carro no posto de gasolina.', 'posto', 'ô'),
    ('Fui ao posto médico.', 'posto', 'ô'),
    ('Ele ocupa um posto na empresa.', 'posto', 'ô'),
    ('O soldado abandonou o posto.', 'posto', 'ô'),
    ('O posto da GNR fica perto.', 'posto', 'ô'),
    ('O assunto foi posto de lado.', 'posto', 'ô'),
    ('O risco foi posto em causa.', 'posto', 'ô'),
    ('Ele tem um posto elevado.', 'posto', 'ô'),
    ('O sol já se tinha posto.', 'posto', 'ô'),
    ('Eu posto fotos todos os dias.', 'posto', 'ó'),
    ('Eu posto no blogue às segundas.', 'posto', 'ó'),
    ('Hoje posto a foto.', 'posto', 'ó'),
    ('Eu posto sempre os resultados online.', 'posto', 'ó'),
    ('Eu posto as fotografias da viagem.', 'posto', 'ó'),
    ('Não posto nada nas redes sociais.', 'posto', 'ó'),
    ('Amanhã eu posto o vídeo.', 'posto', 'ó'),
    ('Eu posto-me à porta.', 'posto', 'ó'),
    ('Eu posto uma mensagem por semana.', 'posto', 'ó'),
    ('Eu posto o link no grupo.', 'posto', 'ó'),
    ('Raramente posto alguma coisa.', 'posto', 'ó'),
    ('Eu posto todas as noites.', 'posto', 'ó'),
    ('Eu posto o meu trabalho no site.', 'posto', 'ó'),
    ('Acordei cansado e solto o cão.', 'solto', 'ó'),
    ('Fico calado e solto um suspiro.', 'solto', 'ó'),
    ('Deixo tudo arrumado e solto os cães.', 'solto', 'ó'),
    ('Tenho o cão preso e solto-o à tarde.', 'solto', 'ó'),
    ('Eu posto isto no Facebook todos os dias.', 'posto', 'ó'),
    ('Eu posto isso no grupo.', 'posto', 'ó'),
    ('Nunca posto isso online.', 'posto', 'ó'),
    ('Amanhã posto isto no blog.', 'posto', 'ó'),
    ('Eu já posto isto.', 'posto', 'ó'),
    ('Eu posto que nem um louco.', 'posto', 'ó'),
    ('Tinha posto a mesa.', 'posto', 'ô'),
    ('Devia tê-lo posto com o meu pai.', 'posto', 'ô'),
])
def test_mark(sentence, word, vowel):
    assert _mark(sentence, word) == vowel


@pytest.mark.xfail(strict=True, reason="1sg postar after a fronted adverbial reads as the participle")
@pytest.mark.parametrize("sentence, word, vowel", [
    ('Às vezes posto vídeos no Instagram.', 'posto', 'ó'),
    ('Quando viajo, posto fotografias.', 'posto', 'ó'),
])
def test_mark_1sg_after_adverbial(sentence, word, vowel):
    assert _mark(sentence, word) == vowel


@pytest.mark.parametrize("sentence, sense", [
    ("O plano foi posto em prática.", "placed"),
    ("Tinha posto a mesa.", "placed"),
    ("Eu posto fotos.", "post"),
])
def test_posto_sense(sentence, sense):
    words = tokenize(sentence)
    idx = next(i for i, t in enumerate(words) if _strip_edge(t) == "posto")
    assert guess_sense(words, idx, proper=proper_flags(sentence)[idx]) == sense
