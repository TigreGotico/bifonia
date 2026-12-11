"""The plural of a noun pair in -a or -e gets the reading of its sense."""
import csv
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

import pytest

from bifonia import (
    AMBIGUOUS_WORDS, HOMOGRAPHS, add_extra_diacritics, disambiguate, guess_pos, guess_sense,
    is_ambiguous, tokenize,
)
from bifonia.data import PLURAL_DEFAULT, SENSE_POS

ROOT = Path(__file__).resolve().parent.parent
GENERATED_FORMS = 12
GENERATED_ROWS = 33


@pytest.fixture(scope="module")
def gen():
    spec = importlib.util.spec_from_file_location("gen_plural_forms", ROOT / "scripts" / "gen_plural_forms.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _sense(sentence, word):
    words = tokenize(sentence)
    return guess_sense(words, [w.strip(".,") for w in words].index(word))


# The reading of the plural is the reading of the singular in the same frame.
@pytest.mark.parametrize("plural, singular, plural_text, singular_text", [
    ("bolas", "bola", "As bolas são azuis.", "A bola é azul."),
    ("formas", "forma", "As formas do bolo.", "A forma do bolo."),
    ("formas", "forma", "As formas de bolo no forno.", "A forma de bolo no forno."),
    ("cortes", "corte", "Os cortes de carne.", "O corte de carne."),
    ("sedes", "sede", "As sedes das empresas.", "A sede da empresa."),
])
def test_the_plural_takes_the_sense_of_the_singular_in_the_same_frame(plural, singular, plural_text, singular_text):
    assert _sense(plural_text, plural) == _sense(singular_text, singular)


@pytest.mark.parametrize("sentence, plural, sense, mark", [
    ("As bolas são azuis.", "bolas", "ball", "bólas"),
    ("As formas do bolo.", "formas", "shape", "fórmas"),
    ("Os cortes de carne.", "cortes", "cut", "córtes"),
    ("As formas de bolo no forno.", "formas", "mould", "fôrmas"),
])
def test_the_plural_is_written_with_the_mark_of_its_sense(sentence, plural, sense, mark):
    assert _sense(sentence, plural) == sense
    assert mark in add_extra_diacritics(sentence).split()


def test_the_plural_ipa_is_the_singular_ipa_and_the_plural_ending():
    words = tokenize("As formas de bolo no forno.")
    assert disambiguate(words, 1) == HOMOGRAPHS["forma"]["mould"] + "ʃ" == "ˈfoɾmɐʃ"


def test_the_singular_readings_do_not_change():
    assert add_extra_diacritics("A bola é azul.") == "A bóla é azul."
    assert add_extra_diacritics("A forma do bolo.") == "A fórma do bolo."
    assert add_extra_diacritics("O corte de carne.") == "O córte de carne."


def test_a_close_o_plural_in_os_is_not_resolved_by_this_change():
    assert add_extra_diacritics("Os molhos de tomate.") == "Os molhos de tomate."
    assert add_extra_diacritics("Os jogos de hoje.") == "Os jogos de hoje."
    assert not is_ambiguous("molhos") and not is_ambiguous("jogos")


def test_a_plural_that_is_a_headword_keeps_its_rows(gen):
    heads = {r["word"] for r in gen.read_roster()}
    assert {"pesas", "olhas", "soltas"} <= heads
    assert not {"pesas", "olhas", "soltas"} & {r["word"] for r in gen.generate(gen.read_roster())}
    assert HOMOGRAPHS["pesas"]["weights"] == "ˈpezɐʃ"


def test_a_verb_only_sense_is_no_evidence_outside_a_second_person_frame():
    assert HOMOGRAPHS["somas"]["add"] == "ˈsɔmɐʃ"
    assert add_extra_diacritics("Os valores somas são grandes.") == "Os valores somas são grandes."
    assert guess_sense(tokenize("Os valores somas são grandes."), 2) is None


def test_the_demonstrative_estes_is_not_a_plural_headword():
    assert "estes" not in AMBIGUOUS_WORDS


def test_the_lect_override_of_the_singular_reaches_the_plural():
    assert add_extra_diacritics("As somas são grandes.", "pt-BR") == "As sômas são grandes."


@pytest.mark.parametrize("sentence, plural", [
    ("As bolas são azuis.", "bolas"), ("Os cortes.", "cortes"), ("Comprei umas formas novas.", "formas"),
    ("Rolas e pombas.", "rolas"), ("Tu somas os valores.", "somas"), ("Tu formas uma boa equipa.", "formas"),
])
def test_the_pos_is_the_pos_of_the_row_of_the_chosen_sense(sentence, plural):
    words = tokenize(sentence)
    idx = [w.strip(".,") for w in words].index(plural)
    assert guess_pos(words, idx) == SENSE_POS[plural][guess_sense(words, idx)]


CUTS = [
    ("Pelo a perna de porco e faço-lhe cortes.", "Pélo a perna de porco e faço-lhe córtes."),
    ("Aos cortes orçamentais.", "Aos córtes orçamentais."),
    ("Os cortes significativos.", "Os córtes significativos."),
    ("Antes de fazer o sumo natural, pelo o abacaxi com cortes precisos.",
     "Antes de fazer o sumo natural, pélo o abacaxi com córtes precisos."),
    ("Sem cortes nem censura.", "Sem córtes nem censura."),
    ("Se o nego da câmara municipal anunciar cortes de água, guarda um pouco em casa.",
     "Se o nêgo da câmara municipal anunciar córtes de água, guarda um pouco em casa."),
]


@pytest.mark.parametrize("lect", ["pt-PT", "pt-BR"])
@pytest.mark.parametrize("sentence, expected", CUTS + [
    ("As cortes do reino.", "As côrtes do reino."),
    ("As cortes europeias reuniram-se.", "As côrtes europeias reuniram-se."),
    ("Cortes medievais administravam o porto.", "Côrtes medievais administravam o pôrto."),
    ("As cortes.", "As côrtes."),
    ("Os cortes.", "Os córtes."),
    ("As sedes.", "As sedes."),
    ("Tenho sedes.", "Tenho sedes."),
    ("As sedes das empresas.", "As sédes das empresas."),
    ("Formas, cortes e torres.", "Fórmas, córtes e tôrres."),
    ("Os cortes reais nos salários doem.", "Os córtes reais nos salários doem."),
    ("Os cortes gerais da despesa.", "Os córtes gerais da despesa."),
    ("Cortes de água.", "Córtes de água."),
    ("Foi prato habitual das cortes.", "Foi prato habitual das côrtes."),
    ("O prato dos cortes.", "O prato dos córtes."),
    ("As antigas cortes.", "As antigas côrtes."),
    ("Os grandes cortes.", "Os grandes córtes."),
    ("Todos os cortes.", "Todos os córtes."),
    ("São mais pessoas, não forças.", "São mais pessoas, não fôrças."),
    ("Tens problemas, não interesses.", "Tens problemas, não interêsses."),
    ("Congelo ovos em formas de gelo.", "Congélo ovos em fôrmas de gêlo."),
    ("Tenho muitas formas de gelo.", "Tenho muitas fôrmas de gêlo."),
    ("Gelo a água nas formas para fazer cubos.", "Gélo a água nas fórmas para fazer cubos."),
    ("Há várias formas de fazer isso.", "Há várias fórmas de fazer isso."),
    ("Existem outras formas de fazer negócio.", "Existem outras fórmas de fazer negócio."),
    ("Há formas para fazer isso.", "Há fórmas para fazer isso."),
    ("Retirei as formas de bolo do forno.", "Retirei as fôrmas de bolo do forno."),
    ("Há formas de vida em Marte?", "Há fórmas de vida em Marte?"),
    ("São formas de arte.", "São fórmas de arte."),
    ("As formas de pagamento.", "As fórmas de pagamento."),
    ("As formas de governo.", "As fórmas de govêrno."),
    ("Há formas de cozinhar peixe.", "Há fórmas de cozinhar peixe."),
    ("Aprendi formas para assar um frango.", "Aprendi fórmas para assar um frango."),
    ("As empresas fazem cortes.", "As empresas fazem córtes."),
    ("As empresas fizeram cortes nos salários.", "As empresas fizeram córtes nos salários."),
    ("As medidas de cortes foram aprovadas.", "As medidas de córtes foram aprovadas."),
    ("As câmaras anunciaram cortes de água.", "As câmaras anunciaram córtes de água."),
    ("Algumas famílias sofreram cortes de luz.", "Algumas famílias sofreram córtes de luz."),
    ("Muitas escolas tiveram cortes.", "Muitas escolas tiveram córtes."),
    ("As pessoas temem cortes.", "As pessoas temem córtes."),
    ("Duas semanas de cortes de energia.", "Duas semanas de córtes de energia."),
    ("Às vezes há cortes de luz.", "Às vezes há córtes de luz."),
    ("Nas férias houve cortes de água.", "Nas férias houve córtes de água."),
    ("Os novos cortes.", "Os novos córtes."),
    ("Para as pessoas cortes são sempre maus.", "Para as pessoas córtes são sempre maus."),
    ("Para as famílias cortes nos apoios são graves.", "Para as famílias córtes nos apoios são graves."),
    ("Para as empresas cortes são um risco.", "Para as empresas córtes são um risco."),
    ("As grandes cortes.", "As grandes côrtes."),
    ("Os grandes cortes.", "Os grandes córtes."),
    ("Os sucessivos cortes.", "Os sucessivos córtes."),
    ("As primeiras cortes.", "As primeiras côrtes."),
    ("Comprei formas para assar bolos.", "Comprei fórmas para assar bolos."),  # limit: ways or tins
    ("Usa formas para cozer pão.", "Usa fórmas para cozer pão."),  # limit: ways or tins
    ("Comprei formas para assar um bolo.", "Comprei fórmas para assar um bolo."),  # limit: ways or tins
    ("Há formas para fazer pão sem forno.", "Há fórmas para fazer pão sem forno."),
    ("Há formas para fazer bolos sem açúcar.", "Há fórmas para fazer bolos sem açúcar."),
    ("Existem formas para fazer queijo em casa.", "Existem fórmas para fazer queijo em casa."),
    ("Aprendi formas para cozer pão mais depressa.", "Aprendi fórmas para cozer pão mais depressa."),
    ("Comprei formas de silicone.", "Comprei fôrmas de silicone."),
    ("Os cortes do reino.", "Os córtes do reino."),
    ("Se forças o motor, ele avaria.", "Se fórças o motor, ele avaria."),
])

def test_a_plural_takes_a_sense_on_evidence_or_its_default(sentence, expected, lect):
    assert add_extra_diacritics(sentence, lect) == expected


@pytest.mark.parametrize("lect", ["pt-PT", "pt-BR"])
@pytest.mark.parametrize("sentence", [
    "Modelo bolas de massa.", "Antes de ir ao forno, modelo as bolas de bolacha.",
    "Modelo a carne picada em pequenas bolas.", "As bolas de Berlim.", "Engodo as carpas com bolas de massa.",
])
def test_the_plural_of_bola_is_the_ball_whatever_the_loaf_cues_say(sentence, lect):
    marked = add_extra_diacritics(sentence, lect)
    assert "bólas" in marked and "bôlas" not in marked
    assert "loaf" not in HOMOGRAPHS["bolas"]


@pytest.mark.xfail(strict=True, reason="the loaf cue fires on de Berlim and de massa: the expected mark is bóla")
@pytest.mark.parametrize("sentence", ["Comi uma bola de Berlim.", "Modelo uma bola de massa."])
def test_the_singular_loaf_cue_does_not_fire_on_a_ball_of_dough_or_a_berlin(sentence):
    assert "bóla" in add_extra_diacritics(sentence)



@pytest.mark.parametrize("lect", ["pt-PT", "pt-BR"])
@pytest.mark.parametrize("sentence, expected", [
    ("Espero que não cortes o pão.", "Espero que não córtes o pão."),
    ("Não te interesses por isso.", "Não te interésses por isso."),
    ("Espero que tu interesses os alunos.", "Espero que tu interésses os alunos."),
    ("Se tu cercas a casa, ganhas.", "Se tu cércas a casa, ganhas."),
    ("Quero que tu sedes o doente.", "Quero que tu sedes o doente."),
    ("Tu bolas um plano.", "Tu bolas um plano."),
    ("Tu tolas tudo.", "Tu tolas tudo."),
    ("Tu formas uma boa equipa.", "Tu fórmas uma boa equipa."),
    ("Não cortes o pão.", "Não córtes o pão."),
    ("Tu não cortes o pão.", "Tu não córtes o pão."),
    ("Tu forças a porta.", "Tu fórças a porta."),
    ("Tu te interesses.", "Tu te interésses."),
])
def test_a_second_person_frame_makes_the_plural_a_verb(sentence, expected, lect):
    assert add_extra_diacritics(sentence, lect) == expected


def test_tu_somas_follows_the_lect_override():
    assert add_extra_diacritics("Tu somas os valores.", "pt-PT") == "Tu sómas os valores."
    assert add_extra_diacritics("Tu somas os valores.", "pt-BR") == "Tu sômas os valores."


def test_a_second_person_form_without_a_verb_sense_has_no_sense():
    assert guess_sense(tokenize("Tu bolas um plano."), 1) is None
    assert guess_sense(tokenize("Tu somas os valores."), 1) == "add"


def test_a_plural_adjective_after_the_noun_is_no_evidence_against_it():
    assert _sense("Aos cortes orçamentais.", "cortes") == "cut"
    assert _sense("Nem o namoro escapou aos cortes orçamentais que fizemos.", "cortes") == "cut"


def test_the_plural_sentences_are_never_worse_than_the_unmarked_base():
    rows = list(csv.DictReader((ROOT / "tests" / "data" / "plural_sentences.tsv").open(encoding="utf-8"),
                               delimiter="\t"))
    assert len(rows) == 127
    counts, worse = Counter(), []
    for row in rows:
        plain = re.findall(r"\w+", row["sentence"])
        at = [w.lower() for w in plain].index(row["form"])
        for lect, base in (("pt-PT", "open"), ("pt-BR", "closed")):
            token = re.findall(r"\w+", add_extra_diacritics(row["sentence"], lect))[at].lower()
            reading = "open" if set(token) & set("óé") else "closed" if set(token) & set("ôê") else base
            kind = "right" if reading == row["expected"] else (
                "wrong, base right" if base == row["expected"] else "wrong, base wrong")
            counts[(lect, kind)] += 1
            if kind == "wrong, base right":
                worse.append((lect, row["sentence"], token))
    assert worse == []
    assert counts == {("pt-PT", "right"): 126, ("pt-PT", "wrong, base wrong"): 1,
                      ("pt-BR", "right"): 120, ("pt-BR", "wrong, base wrong"): 7}


def test_the_defaults_come_from_the_table(gen):
    assert gen.PLURAL_DEFAULT == PLURAL_DEFAULT
    assert PLURAL_DEFAULT["cortes"] == "cut" and "sedes" not in PLURAL_DEFAULT


def test_the_corpus_marks_of_cortes_are_pinned():
    marks = Counter()
    for line in (ROOT / "bifonia" / "data" / "corpus.jsonl").open(encoding="utf-8"):
        sentence = json.loads(line)["sentence"]
        if re.search(r"\bcortes\b", sentence, re.I):
            marked = re.findall(r"\w+", add_extra_diacritics(sentence))
            marks[marked[[w.lower() for w in re.findall(r"\w+", sentence)].index("cortes")].lower()] += 1
    assert marks == {"córtes": 56, "côrtes": 6}


def test_the_generated_table_is_pinned(gen):
    rows = gen.generate(gen.read_roster())
    assert len(rows) == GENERATED_ROWS
    assert len({r["word"] for r in rows}) == GENERATED_FORMS


def test_the_table_equals_the_script_output(gen):
    assert gen.TABLE.read_text(encoding="utf-8") == gen.render(gen.generate(gen.read_roster()))


def test_the_check_option_exits_zero(gen, monkeypatch):
    monkeypatch.setattr("sys.argv", ["gen_plural_forms.py", "--check"])
    assert gen.main() == 0
