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
    ("Torno mágica uma noite especial.", "Tórno mágica uma noite especial."),
    ("Torno pública uma semana cheia.", "Tórno pública uma semana cheia."),
    ("Torno pública uma semana bonita.", "Tórno pública uma semana bonita."),
    ("Torno mágica uma tarde chuvosa.", "Tórno mágica uma tarde chuvosa."),
    ("Torno lógico um dia normal.", "Tórno lógico um dia normal."),
    ("Torno mágica uma noite com amigos.", "Tórno mágica uma noite com amigos."),
    ("Torno épica uma noite sem fim.", "Tórno épica uma noite sem fim."),
    ("Torno histórica uma noite como esta.", "Tórno histórica uma noite como esta."),
    ("Torno histórico um dia em que todos venceram.", "Tórno histórico um dia em que todos venceram."),
    ("Torno histórico um dia entre muitos.", "Tórno histórico um dia entre muitos."),
    ("Torno mágica uma noite clara.", "Tórno mágica uma noite clara."),
    ("Torno mágica uma noite fria.", "Tórno mágica uma noite fria."),
    ("Torno mágica uma noite sombria.", "Tórno mágica uma noite sombria."),
    ("Torno pública uma semana vazia.", "Tórno pública uma semana vazia."),
    ("Torno pública uma semana depois.", "Tórno pública uma semana depois."),
    ("Torno histórico um dia hoje.", "Tórno histórico um dia hoje."),
    ("Torno histórica uma noite amanhã.", "Tórno histórica uma noite amanhã."),
    ("Torno pública uma semana depois. Caiu tudo.", "Tórno pública uma semana depois. Caiu tudo."),
    ("Torno histórico um dia seu.", "Tórno histórico um dia seu."),
    ("Torno público um dia europeu de luto.", "Tórno público um dia europeu de luto."),
    ("Torno histórico um dia europeu sem carros.", "Tórno histórico um dia europeu sem carros."),
    ("Torno histórico um dia judeu.", "Tórno histórico um dia judeu."),
    ("Torno histórico um dia ateu.", "Tórno histórico um dia ateu."),
    ("Torno mágico um dia plebeu.", "Tórno mágico um dia plebeu."),
    ("Torno histórico um dia hebreu.", "Tórno histórico um dia hebreu."),
    ("Selo histórico uma semana depois valeu ouro.", "Sêlo histórico uma semana depois valeu ouro."),
    ("Selo histórico um dia depois apareceu.", "Sêlo histórico um dia depois apareceu."),
    ("Torno histórico um dia. Caiu tudo.", "Tórno histórico um dia. Caiu tudo."),
    ("Torno histórico um dia destes.", "Tórno histórico um dia destes."),
    ("Torno histórico um dia, e todos venceram.", "Tórno histórico um dia, e todos venceram."),
    ("Torno histórico este dia acabou.", "Tórno histórico este dia acabou."),
    ("Torno histórico um dia inteiro especial.", "Tórno histórico um dia inteiro especial."),
    ("Selo histórico um dia inteiro valerá muito.", "Sêlo histórico um dia inteiro valerá muito."),
    ("Erro ortográfico um dia aparece no texto.", "Êrro ortográfico um dia aparece no texto."),
])
def test_time_adverbial_after_adjective_is_not_factitive_object(text, expected):
    assert add_extra_diacritics(text, lang="pt-PT") == expected


def test_a_preposition_or_an_adjective_after_the_time_phrase_is_not_a_verb():
    from bifonia.noun_rules import _finite_after
    assert not _finite_after(["para"], 0)
    assert not _finite_after(["clara"], 0)
    assert _finite_after(["valerá"], 0)
