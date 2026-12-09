"""The pt-BR misses of the bifonia_test set: forma, sede and the noun/verb pairs
apoio, rodo, bolo, cerca, tropeço and este.

Readings come from Wiktionary (en) pt-BR lines, Priberam marks (forma |ó|, sede
|ê| and |é|, tropeço |ê|, este |é| and |ê|) and Michaelis (este, sede, forma).
Open vowel = acute, closed = circumflex.
"""
import pytest

from bifonia import add_extra_diacritics

# (sentence, pt-BR output)
BR = [
    # the eight rows of the set that tugaphone read wrongly
    ("A forma do produto é redonda.", "A fórma do produto é redonda."),
    ("Eu apoio a sua decisão.", "Eu apóio a sua decisão."),
    ("A loja fica na zona este da cidade.", "A loja fica na zona éste da cidade."),
    ("Eu rodo o programa de novo.", "Eu ródo o programa de novo."),
    ("Eu bolo um plano melhor.", "Eu bólo um plano melhor."),
    ("Ele cerca o terreno com arame.", "Ele cérca o terreno com arame."),
    ("Eu tropeço sempre nesse degrau.", "Eu tropéço sempre nesse degrau."),
    ("Eu apoio vocês e agradeço o apoio.", "Eu apóio vocês e agradeço o apôio."),
    # sede: thirst closed, seat open, both in one sentence
    ("Estou com sede na sede do clube.", "Estou com sêde na séde do clube."),
    ("Estamos com sede perto da sede da empresa.", "Estamos com sêde perto da séde da empresa."),
    ("A empresa está com sede em Lisboa.", "A empresa está com séde em Lisboa."),
    ("Tenho sede de justiça.", "Tenho sêde de justiça."),
    ("A sede social fica no centro.", "A séde social fica no centro."),
    # the other sense of each word keeps its mark or stays unmarked
    ("Unte a forma antes de assar a massa.", "Unte a fôrma antes de assar a massa."),
    ("Esta forma de bolo é de alumínio.", "Esta fôrma de bôlo é de alumínio."),
    ("Ele mudou a forma de pensar.", "Ele mudou a fórma de pensar."),
    ("Agradeço o apoio da equipe.", "Agradeço o apôio da equipe."),
    ("Precisamos de apoio técnico.", "Precisamos de apôio técnico."),
    ("Passe o rodo no box.", "Passe o rôdo no box."),
    ("Compre um rodo e um balde.", "Compre um rôdo e um balde."),
    ("O bolo de chocolate acabou.", "O bôlo de chocolate acabou."),
    ("Ela fez um bolo para a festa.", "Ela fez um bôlo para a festa."),
    ("A cerca do quintal é de madeira.", "A cêrca do quintal é de madeira."),
    ("Cerca de dez pessoas vieram.", "Cêrca de dez pessoas vieram."),
    ("Foi só um tropeço sem importância.", "Foi só um tropêço sem importância."),
    ("Este produto está em promoção.", "Este produto está em promoção."),
    ("Este livro é meu.", "Este livro é meu."),
    ("Compro este para você.", "Compro este para você."),
    ("O sol nasce no este.", "O sol nasce no éste."),
    ("Ficamos a este de Lisboa.", "Ficamos a éste de Lisboa."),
    ("Estou com muita sede depois da corrida.", "Estou com muita sêde depois da corrida."),
    ("A sede da empresa fica no centro.", "A séde da empresa fica no centro."),
]


@pytest.mark.parametrize("sentence, expected", BR)
def test_pt_br_marks(sentence, expected):
    assert add_extra_diacritics(sentence, "pt-BR") == expected


def test_apoio_verb_is_open_in_brazil_only():
    # Wiktionary apoio: Portugal /ɐˈpoj.u/ for the verb and the noun.
    assert add_extra_diacritics("Eu apoio a sua decisão.", "pt-BR") == "Eu apóio a sua decisão."
    assert add_extra_diacritics("Eu apoio a sua decisão.") == "Eu apôio a sua decisão."
    assert add_extra_diacritics("Eu apoio a sua decisão.", "pt-AO") == "Eu apôio a sua decisão."


@pytest.mark.parametrize("word, noun, verb", [
    ("rodo", "rôdo", "ródo"), ("bolo", "bôlo", "bólo"),
    ("cerca", "cêrca", "cérca"), ("tropeço", "tropêço", "tropéço"),
])
def test_noun_verb_pairs_read_the_same_in_portugal(word, noun, verb):
    # Wiktionary gives Portugal the same vowels as Brazil for these four.
    assert add_extra_diacritics(f"O {word} aqui.") == f"O {noun} aqui."
    assert add_extra_diacritics(f"Eu {word} aqui.") == f"Eu {verb} aqui."
