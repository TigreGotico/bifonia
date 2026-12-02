"""An object pronoun (o/a/os/as) before a roster word after a trigger is a proclitic,
so the word is the verb. Expected vowels come from the VERB rows of
bifonia/data/heterophonic_homographs.csv (olho ɔ, jogo ɔ, peso ɛ, gosto ɔ,
começo ɛ, almoço ɔ, acordo ɔ, governo ɛ)."""
import pytest

from bifonia import add_extra_diacritics

VERB = [
    ("Eu não o olho.", "Eu não o ólho."),
    ("Nunca o jogo fora.", "Nunca o jógo fóra."),
    ("Eu não a peso.", "Eu não a péso."),
    ("Já o jogo bem.", "Já o jógo bem."),
    ("Só a peso quando chega.", "Só a péso quando chega."),
    ("Ele também o gosto muito.", "Ele também o gósto muito."),
    ("Se o começo agora, acabo cedo.", "Se o coméço agora, acabo cedo."),
    ("Ele diz que o acordo cedo.", "Ele diz que o acórdo cedo."),
    ("Eu sei porque o governo mal.", "Eu sei porque o govérno mal."),
    ("Eu nunca o acordo cedo.", "Eu nunca o acórdo cedo."),
    ("Nunca os olho.", "Nunca os ólho."),
    ("Eu já as peso.", "Eu já as péso."),
    ("Eu não o governo.", "Eu não o govérno."),
    ("Se o almoço agora, não janto.", "Se o almóço agora, não janto."),
    ("Também a olho com atenção.", "Também a ólho com atenção."),
    ("Quando o jogo bem, ganho.", "Quando o jógo bem, ganho."),
]

# Article + noun: the output on origin/dev, unchanged.
NOUN = [
    ("Não vi o jogo.", "Não vi o jôgo."),
    ("Ele diz que o jogo começa às oito.", "Ele diz que o jôgo começa às oito."),
    ("Quando o peso aumenta, paro.", "Quando o pêso aumenta, paro."),
    ("Só o governo decide.", "Só o govêrno decide."),
    ("Já o almoço estava pronto.", "Já o almôço estava pronto."),
    ("Não o jogo de ontem foi bom.", "Não o jôgo de ontem foi bom."),
    ("Nunca o peso do saco aumenta.", "Nunca o pêso do saco aumenta."),
    ("Se o governo cair, saio.", "Se o govêrno cair, saio."),
    ("Já o acordo estava assinado.", "Já o acôrdo estava assinado."),
    ("Também o gosto dela é estranho.", "Também o gôsto dela é estranho."),
    ("Nem o jogo nem o almoço.", "Nem o jôgo nem o almôço."),
    # A trigger after a verb, or a bare clause end after a conjunction, is no proclitic.
    ("Não é só o jogo.", "Não é só o jôgo."),
    ("Ele perdeu também o emprego.", "Ele perdeu também o emprêgo."),
    ("Vi já o jogo.", "Vi já o jôgo."),
    ("Falta ainda o almoço.", "Falta ainda o almôço."),
    ("Ele ganhou sempre o jogo.", "Ele ganhou sempre o jôgo."),
    ("Perdi também o gosto.", "Perdi também o gôsto."),
    ("Não é só o peso.", "Não é só o pêso."),
    ("É sempre o governo.", "É sempre o govêrno."),
    ("Resta só o começo.", "Resta só o comêço."),
    ("Foi também a força.", "Foi também a fôrça."),
    ("Hoje é só o almoço.", "Hoje é só o almôço."),
    ("Assinaram já o acordo.", "Assinaram já o acôrdo."),
    ("Mudou só o governo.", "Mudou só o govêrno."),
    ("Ele disse que o jogo.", "Ele disse que o jôgo."),
    ("Quero que o governo.", "Quero que o govêrno."),
    ("Não sei se o acordo.", "Não sei se o acôrdo."),
    ("Sabes que o olho.", "Sabes que o ôlho."),
    ("Quando o almoço.", "Quando o almôço."),
    ("Também o governo aprovou a lei.", "Também o govêrno aprovou a lei."),
    ("Já o jogo de ontem foi adiado.", "Já o jôgo de ontem foi adiado."),
    ("Só o começo custa.", "Só o comêço custa."),
    ("Ainda o almoço não estava pronto.", "Ainda o almôço não estava pronto."),
    ("Sempre o gosto pela música o acompanhou.", "Sempre o gôsto pela música o acompanhou."),
    ("Já o peso do saco era grande.", "Já o pêso do saco era grande."),
    ("Só o jogo interessa.", "Só o jôgo interessa."),
    ("Também o acordo foi assinado.", "Também o acôrdo foi assinado."),
    ("Ainda o governo não decidiu.", "Ainda o govêrno não decidiu."),
    ("Sempre o apoio dos pais ajudou.", "Sempre o apoio dos pais ajudou."),
    ("Eu já o jogo conhecia bem.", "Eu já o jôgo conhecia bem."),
    ("Ela também o governo critica.", "Ela também o govêrno critica."),
    ("Hoje também o jogo foi bom.", "Hoje também o jôgo foi bom."),
    ("Disse que só o governo pode.", "Disse que só o govêrno pode."),
    ("Mas já o almoço estava servido.", "Mas já o almôço estava servido."),
    ("Talvez o jogo comece cedo.", "Talvez o jôgo comece cedo."),
    ("Talvez o almoço seja às duas.", "Talvez o almôço seja às duas."),
    ("Nunca o jogo foi tão bom.", "Nunca o jôgo foi tão bom."),
    ("Não o acordo de paz.", "Não o acôrdo de paz."),
    ("Jamais o governo cedeu.", "Jamais o govêrno cedeu."),
    ("Nada o peso muda.", "Nada o pêso muda."),
    ("Ninguém o gosto estraga.", "Ninguém o gôsto estraga."),
    ("Quando o governo cai, saio.", "Quando o govêrno cai, saio."),
    ("Porque o jogo acabou, fui.", "Porque o jôgo acabou, fui."),
    ("Se o almoço está pronto, vamos.", "Se o almôço está pronto, vamos."),
    ("Como o jogo acabou, fui.", "Como o jôgo acabou, fui."),
    ("Enquanto o governo decide, espero.", "Enquanto o govêrno decide, espero."),
    ("Sei que o acordo foi assinado.", "Sei que o acôrdo foi assinado."),
    ("Foi só o almoço que custou.", "Foi só o almôço que custou."),
    ("Ele sempre o jogo preferiu.", "Ele sempre o jôgo preferiu."),
    ("O árbitro viu já o jogo.", "O árbitro viu já o jôgo."),
    ("Perdeu só o peso.", "Perdeu só o pêso."),
    ("Quer também o governo.", "Quer também o govêrno."),
    ("Tinha ainda o almoço.", "Tinha ainda o almôço."),
    ("Cada vez mais o jogo.", "Cada vez mais o jôgo."),
    ("Só, o jogo.", "Só, o jôgo."),
    ("Mas só o jogo importa.", "Mas só o jôgo importa."),
    ("Dizem que também o governo falhou.", "Dizem que também o govêrno falhou."),
    ("Começou já o jogo.", "Começou já o jôgo."),
    ("Vale só o gosto.", "Vale só o gôsto."),
]


@pytest.mark.parametrize("text,expected", VERB)
def test_proclitic_before_roster_word_is_verb(text, expected):
    assert add_extra_diacritics(text) == expected


@pytest.mark.parametrize("text,expected", NOUN)
def test_article_before_roster_word_stays_noun(text, expected):
    assert add_extra_diacritics(text) == expected
