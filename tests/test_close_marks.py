"""A sense with a closed stressed vowel in the roster gets its circumflex mark.

The rules of orthography2ipa read a bare stressed e or o open, so the mark is the only
signal that forces the closed reading of a noun such as *modelo* [muˈdelu] (the verb,
*eu modelo*, is [muˈdɛlu]). The guard test covers every sense of the roster.
"""
import re

import pytest

from bifonia import add_extra_diacritics, guess_sense, tokenize, _DIACRITIZED
from bifonia.data import HOMOGRAPHS

_VOWELS = "aeiouɐɨɛɔ"

# (word, sense) pairs that fail the guard for a reason outside the mark table.
KNOWN_FAILURES: list = []


def _stressed_vowel(ipa):
    found = re.search(f"ˈ[^{_VOWELS}]*([{_VOWELS}])", ipa)
    return found and found.group(1)


def test_every_mid_vowel_sense_is_read_with_the_vowel_of_the_roster():
    g2p = pytest.importorskip("orthography2ipa").G2P("pt-PT")
    wrong = []
    for word, senses in HOMOGRAPHS.items():
        for sense, ipa in senses.items():
            if _stressed_vowel(ipa) not in tuple("eɛoɔ"):
                continue
            written = _DIACRITIZED.get((word, sense), word)
            if _stressed_vowel(g2p.transcribe_word(written)) != _stressed_vowel(ipa):
                wrong.append((word, sense))
    assert wrong == KNOWN_FAILURES


@pytest.mark.parametrize("sentence, expected", [
    ("O réu foi julgado na corte.", "O réu foi julgado na côrte."),
    ("A corte marcial condenou o soldado.", "A côrte marcial condenou o soldado."),
    ("Deixei a roupa de molho.", "Deixei a roupa de môlho."),
    ("Ela carrega o peso da culpa.", "Ela carrega o pêso da culpa."),
    ("A sua opinião tem muito peso.", "A sua opinião tem muito pêso."),
    ("O peso argentino caiu.", "O pêso argentino caiu."),
    ("O vidro tem um rego fundo.", "O vidro tem um rêgo fundo."),
    ("Sentamo-nos em torno da mesa.", "Sentamo-nos em tôrno da mesa."),
    ("Ele fechou a carta com um selo de cera.", "Ele fechou a carta com um sêlo de cera."),
    ("O selo de ouro marca a joia.", "O sêlo de ouro marca a joia."),
    ("O selo de garantia está na caixa.", "O sêlo de garantia está na caixa."),
    ("A cantora assinou com um selo discográfico.", "A cantora assinou com um sêlo discográfico."),
    ("Ele é um homem de bom estofo.", "Ele é um homem de bom estôfo."),
    ("O atropelo do peão foi grave.", "O atropêlo do peão foi grave."),
    ("O lobo-do-mar contou histórias.", "O lôbo-do-mar contou histórias."),
    ("O lobo-marinho dorme na rocha.", "O lôbo-marinho dorme na rocha."),
    ("Ele conseguiu entrar à força.", "Ele conseguiu entrar à fôrça."),
    ("Deram-lhe força para continuar.", "Deram-lhe fôrça para continuar."),
    ("Vamos, força, avança!", "Vamos, fôrça, avança!"),
    ("O rodo da cozinha seca o chão.", "O rôdo da cozinha seca o chão."),
    ("Custa cerca de dez euros.", "Custa cêrca de dez euros."),
    ("A cerca do quintal caiu.", "A cêrca do quintal caiu."),
    ("O tropeço dele foi na escada.", "O tropêço dele foi na escada."),
    ("O meu aposto explica o nome.", "O meu apôsto explica o nome."),
    ("O boto nada no rio Amazonas.", "O bôto nada no rio Amazonas."),
    ("O esgoto da rua entupiu.", "O esgôto da rua entupiu."),
    ("O interesse do aluno cresceu.", "O interêsse do aluno cresceu."),
    ("O modelo novo chegou.", "O modêlo novo chegou."),
    ("Ele é um nego bom.", "Ele é um nêgo bom."),
])
def test_a_close_noun_sense_is_written_with_a_circumflex(sentence, expected):
    assert add_extra_diacritics(sentence, "pt-PT") == expected


@pytest.mark.parametrize("sentence, expected", [
    ("Eu modelo o barro.", "Eu modélo o barro."),
    ("Ele cerca o quintal com rede.", "Ele cérca o quintal com rede."),
    ("Espero que isto lhe interesse.", "Espero que isto lhe interésse."),
    ("Eu aposto dez euros.", "Eu apósto dez euros."),
    ("Eu boto o livro na mesa.", "Eu bóto o livro na mesa."),
    ("Eu tropeço na escada.", "Eu tropéço na escada."),
    ("Eu nego tudo.", "Eu négo tudo."),
    ("Eu rodo a chave.", "Eu ródo a chave."),
    ("Eu peso a farinha.", "Eu péso a farinha."),
    ("Eu selo a carta.", "Eu sélo a carta."),
    ("Eu torno a casa mais bela.", "Eu tórno a casa mais bela."),
    ("Eu rego as flores.", "Eu régo as flores."),
    ("Eu estofo o sofá.", "Eu estófo o sofá."),
    ("Eu atropelo o cão.", "Eu atropélo o cão."),
    ("Eu esgoto a piscina.", "Eu esgóto a piscina."),
    ("Ele força a porta.", "Ele fórça a porta."),
])
def test_the_verb_sense_keeps_its_acute_mark(sentence, expected):
    assert add_extra_diacritics(sentence, "pt-PT") == expected


@pytest.mark.parametrize("sentence", ["O modelo novo chegou.", "A cerca do quintal caiu.",
                                      "O esgoto da rua entupiu.", "Ele conseguiu entrar à força."])
def test_pt_br_reads_the_marked_noun_with_the_bare_vowel(sentence):
    """pt-BR closes these vowels bare, so the mark is harmless and no lect row is needed."""
    g2p = pytest.importorskip("orthography2ipa").G2P("pt-BR")
    marked = add_extra_diacritics(sentence, "pt-BR")
    assert marked == add_extra_diacritics(sentence, "pt-PT")
    word = [w for w, m in zip(re.findall(r"\w+", sentence), re.findall(r"\w+", marked)) if w != m][0]
    mark = re.findall(r"\w+", marked)[re.findall(r"\w+", sentence).index(word)]
    assert _stressed_vowel(g2p.transcribe_word(word)) == _stressed_vowel(g2p.transcribe_word(mark))
    assert _stressed_vowel(g2p.transcribe_word(word)) in ("e", "o")


@pytest.mark.parametrize("sentence, idx, sense", [
    ("A côrte marcial condenou o soldado.", 1, "court"),
    ("O pêso da culpa é grande.", 1, "weight"),
    ("O sêlo postal é novo.", 1, "stamp"),
    ("O lôbo uivou na serra.", 1, "wolf"),
    ("A fôrça de vontade é grande.", 1, "strength"),
])
def test_a_form_shared_by_several_senses_still_gives_the_sense_of_its_context(sentence, idx, sense):
    assert guess_sense(tokenize(sentence), idx) == sense
