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
]


@pytest.mark.parametrize("text,expected", VERB)
def test_proclitic_before_roster_word_is_verb(text, expected):
    assert add_extra_diacritics(text) == expected


@pytest.mark.parametrize("text,expected", NOUN)
def test_article_before_roster_word_stays_noun(text, expected):
    assert add_extra_diacritics(text) == expected
