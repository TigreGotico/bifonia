"""Nouns peso and erro keep the closed noun mark; verb controls keep the open mark.
The corte haircut row is a strict xfail for https://github.com/TigreGotico/bifonia/issues/186.

Expected marks: bifonia/data/heterophonic_homographs.csv (peso NOUN ˈpezu, erro NOUN ˈeʁu: closed
[e]). Priberam gives |ê| for erro and the examples used here: "peso ligeiro, médio, pesado",
"erro ortográfico", "salvo erro, há mais de 30 anos", "salvo erro ou omissão".
"""
import pytest

from bifonia import add_extra_diacritics

REASON = ("noun peso/erro gets the open verb mark: "
          "https://github.com/TigreGotico/bifonia/issues/186")

NOUN = [
    ("peso ligeiro, médio, pesado", "pêso ligeiro, médio, pesado"),
    ("o resultado não foi divulgado, salvo erro ou omissão",
     "o resultado não foi divulgado, salvo êrro ou omissão"),
    ("erro ortográfico", "êrro ortográfico"),
    ("o disco foi editado, salvo erro, há mais de 30 anos",
     "o disco foi editado, salvo êrro, há mais de 30 anos"),
]


@pytest.mark.parametrize("text,expected", NOUN)
def test_noun_peso_erro_stay_closed(text, expected):
    assert add_extra_diacritics(text, lang="pt-PT") == expected


def test_corte_orcamental_keeps_open_noun_reading():
    # corte NOUN cutback: ˈkɔɾtɨ (roster row corte,cutback)
    assert add_extra_diacritics("corte orçamental", lang="pt-PT") == "córte orçamental"


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=REASON)
def test_corte_haircut_sense_is_open_in_both_places():
    # Priberam corte 1 |ó|, sense 6: "Modo como se corta o cabelo (ex.: corte curto; corte escadeado)"
    assert (add_extra_diacritics("corte curto; corte escadeado", lang="pt-PT")
            == "córte curto; córte escadeado")


@pytest.mark.parametrize("text,expected", [
    ("eu peso a farinha", "eu péso a farinha"),
    ("peso a farinha", "péso a farinha"),
    ("eu erro muito", "eu érro muito"),
    ("salvo se chover", "salvo se chover"),
    ("Acordo, fico em casa", "Acórdo, fico em casa"),
    ("Choro, fico triste", "Chóro, fico triste"),
    ("Gosto, fico", "Gósto, fico"),
    ("Almoço, fico", "Almóço, fico"),
    ("Peso, explico, repito", "Péso, explico, repito"),
])
def test_verb_controls(text, expected):
    assert add_extra_diacritics(text, lang="pt-PT") == expected


@pytest.mark.parametrize("text,expected", [
    ("Torno prático este plano.", "Tórno prático este plano."),
    ("Renovo periódico um contrato.", "Renóvo periódico um contrato."),
])
def test_factitive_verb_before_adjective_and_determiner(text, expected):
    assert add_extra_diacritics(text, lang="pt-PT") == expected


@pytest.mark.parametrize("text,expected", [
    ("Torno prático o plano.", "Tórno prático o plano."),
    ("Torno pública a notícia.", "Tórno pública a notícia."),
])
def test_factitive_verb_before_adjective_and_a_o(text, expected):
    assert add_extra_diacritics(text, lang="pt-PT") == expected

@pytest.mark.parametrize("text,expected", [
    ("Erro ortográfico a corrigir", "Êrro ortográfico a corrigir"),
    ("Jogo político a sério", "Jôgo político a sério"),
    ("Acordo político a cumprir", "Acôrdo político a cumprir"),
    ("Peso ligeiro a bordo", "Pêso ligeiro a bordo"),
    ("Esforço físico a longo prazo", "Esfôrço físico a longo prazo"),
    ("Erro ortográfico o deixou perplexo", "Êrro ortográfico o deixou perplexo"),
])
def test_noun_phrase_before_a_or_o_keeps_noun_mark(text, expected):
    assert add_extra_diacritics(text, lang="pt-PT") == expected


@pytest.mark.parametrize("text,expected", [
    ("Selo histórico um dia valerá muito", "Sêlo histórico um dia valerá muito"),
    ("Selo histórico uma semana valerá muito", "Sêlo histórico uma semana valerá muito"),
    ("Erro ortográfico um dia aparece.", "Êrro ortográfico um dia aparece."),
    ("Peso ligeiro uma noite pesará pouco.", "Pêso ligeiro uma noite pesará pouco."),
    ("Torno prático um dia o plano simples.", "Tórno prático um dia o plano simples."),
    ("Torno prático um dia inteiro o plano simples.", "Tórno prático um dia inteiro o plano simples."),
    ("Torno mágica esta noite.", "Tórno mágica esta noite."),
    ("Torno histórico este dia.", "Tórno histórico este dia."),
    ("Torno histórico um dia.", "Tórno histórico um dia."),
    ("Torno histórico um dia que ninguém esqueceu.", "Tórno histórico um dia que ninguém esqueceu."),
    ("Torno pública uma semana de trabalho.", "Tórno pública uma semana de trabalho."),
    ("Torno prático um dia de formação.", "Tórno prático um dia de formação."),
    ("Torno ligeira uma hora de estudo.", "Tórno ligeira uma hora de estudo."),
    ("Torno épica uma noite qualquer.", "Tórno épica uma noite qualquer."),
])
def test_time_adverbial_after_adjective_is_not_factitive_object(text, expected):
    assert add_extra_diacritics(text, lang="pt-PT") == expected
