"""pesa, olha and solta (and their plurals): the verb is the default, the noun needs a cue.

The marks are written by hand from the meaning of each sentence (acute = open vowel,
circumflex = closed vowel). The verb is open in both lects (Cunha & Cintra, p. 429 and
p. 431, models levar and lograr); the noun and the adjective are closed (Infopédia pesa,
olha, solta and solto in the unified pronunciation lexicon).
"""
import pytest

from bifonia import add_extra_diacritics

CASES = [
    # pesar: he weighs
    ("A caixa pesa 2,5 kg.", "A caixa pésa 2,5 kg."),
    ("Isso pesa muito.", "Isso pésa muito."),
    ("Quanto pesa a mala?", "Quanto pésa a mala?"),
    ("Ele pesa a farinha na balança.", "Ele pésa a farinha na balança."),
    ("Tu pesas muito pouco.", "Tu pésas muito pouco."),
    ("O pacote pesa cem gramas.", "O pacote pésa cem gramas."),
    # pesa, pesas: a weight
    ("A pesa de ferro caiu no chão.", "A pêsa de ferro caiu no chão."),
    ("As pesas do ginásio estão ali.", "As pêsas do ginásio estão ali."),
    ("Comprei umas pesas para treinar em casa.", "Comprei umas pêsas para treinar em casa."),
    ("Aquela pesa é muito pesada.", "Aquela pêsa é muito pesada."),
    # olhar: he looks
    ("Olha, eu não sei.", "Ólha, eu não sei."),
    ("Ela olha para o mar.", "Ela ólha para o mar."),
    ("Olha só!", "Ólha só!"),
    ("Tu olhas para mim.", "Tu ólhas para mim."),
    ("Ele olha pela janela.", "Ele ólha pela janela."),
    ("Olha para ali!", "Ólha para ali!"),
    # olha: a stew
    ("Comi uma olha podrida.", "Comi uma ôlha podrida."),
    ("A olha estava deliciosa.", "A ôlha estava deliciosa."),
    ("Cozinhei uma olha para o jantar.", "Cozinhei uma ôlha para o jantar."),
    ("As olhas do restaurante são famosas.", "As ôlhas do restaurante são famosas."),
    # soltar: he lets go
    ("Ele solta o cabelo.", "Ele sólta o cabelo."),
    ("Ela solta os cães à noite.", "Ela sólta os cães à noite."),
    ("O professor solta uma gargalhada.", "O professor sólta uma gargalhada."),
    ("O gato solta pêlo no sofá.", "O gato sólta pêlo no sofá."),
    ("O mofo solta esporos no ar.", "O mofo sólta esporos no ar."),
    ("Tu soltas a corda devagar.", "Tu sóltas a corda devagar."),
    # solta: a tether, and the adjective
    ("O cão anda à solta.", "O cão anda à sôlta."),
    ("A corda está solta.", "A corda está sôlta."),
    ("As cordas estão soltas.", "As cordas estão sôltas."),
    ("Ficou com a mão solta.", "Ficou com a mão sôlta."),
    ("O burro ficou à solta no campo.", "O burro ficou à sôlta no campo."),
]


@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
@pytest.mark.parametrize("sentence, expected", CASES)
def test_marked_sentence(sentence, expected, lang):
    assert add_extra_diacritics(sentence, lang=lang) == expected


# (sentence, lect, word, vowel of the stressed syllable): what tugaphone reads
TUGAPHONE = [
    ("A caixa pesa 2,5 kg.", "pt-BR", "ˈpɛzɐ"),
    ("Ela olha para o mar.", "pt-BR", "ˈɔʎɐ"),
    ("Ele solta o cabelo.", "pt-BR", "ˈsɔwtɐ"),
    ("Comi uma olha podrida.", "pt-BR", "ˈoʎɐ"),
    ("A caixa pesa 2,5 kg.", "pt-PT", "ˈpɛzɐ"),
    ("Ela olha para o mar.", "pt-PT", "ˈɔʎɐ"),
    ("Ele solta o cabelo.", "pt-PT", "ˈsɔɫtɐ"),
    ("O cão anda à solta.", "pt-PT", "ˈsoɫtɐ"),
]


@pytest.mark.parametrize("sentence, lang, reading", TUGAPHONE)
def test_tugaphone_reads_the_mark(sentence, lang, reading):
    tugaphone = pytest.importorskip("tugaphone")
    assert reading in tugaphone.phonemize(sentence, lang).split()
