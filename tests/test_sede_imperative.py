"""The 2pl imperative "sede" of «ser» is read as the verb only in an imperative frame.

The frame is "vós", a plural predicative, or "ambos"/"todos" after "sede", with
adverbs skipped. Every other "sede" is a noun: seat (open ɛ) or thirst (closed e).
The imperative takes the closed e, as thirst. Expected values come from the
meaning of each sentence, and the grammar rule: Cunha & Cintra, NGPC p. 405,
"o verbo ser, que faz sê (tu) e sede (vós)".
"""
import pytest

from bifonia import _strip_edge, add_extra_diacritics, guess_pos, guess_sense, tokenize

# sentence, sense
SENTENCES = [
    # the verb
    ("Sede bem-vindos.", "be"),
    ("Sede bem-vindos à nossa casa.", "be"),
    ("Sede felizes.", "be"),
    ("Sede vós bem-vindos.", "be"),
    ("Por favor, sede bem-vindos.", "be"),
    ("Sede sempre justos.", "be"),
    ("Sede pois imitadores de Deus.", "be"),
    ("Sede ambos bem-vindos.", "be"),
    ("Sede muito pacientes com eles.", "be"),
    ("Sede também misericordiosos, como o vosso Pai.", "be"),
    ("Sede sempre amados por todos.", "be"),
    ("Sede já corajosos, meus filhos.", "be"),
    ("Ele disse: Sede fortes.", "be"),
    ("Irmãos, sede sóbrios.", "be"),
    # a plural word after a noun "sede" that does not open its clause
    ("A empresa mudou a sede duas vezes.", "seat"),
    ("Tenho sede todos os dias.", "thirst"),
    ("Têm sede ambos os irmãos.", "thirst"),
    ("Sentimos sede horas a fio.", "thirst"),
    # the seat, after foi, é, como, que
    ("O porto foi sede de uma importante rota comercial medieval.", "seat"),
    ("A cidade foi sede dos Jogos.", "seat"),
    ("Lisboa é sede de várias empresas.", "seat"),
    ("O museu tem como sede um antigo palácio.", "seat"),
    ("A cidade que é sede do governo fica ao sul.", "seat"),
    ("Sede mais nova do partido.", "seat"),
    ("Sede mais antiga do país.", "seat"),
    ("Sede social da empresa foi transferida.", "seat"),
    ("A sede da empresa fica em Lisboa.", "seat"),
    ("A cidade foi escolhida como sede do torneio.", "seat"),
    # the thirst, after que, tanta, muita
    ("Que sede tenho!", "thirst"),
    ("Que sede!", "thirst"),
    ("Tinha tanta sede que bebeu a garrafa toda.", "thirst"),
    ("Tenho muita sede depois do treino.", "thirst"),
    ("Sede, fortes e unidos, ganharemos.", "thirst"),
    ("Sede de poder corrompe quem não tem valores.", "thirst"),
    ("Que sede enorme, preciso de água.", "thirst"),
    ("Sede intensa pode ser sinal de diabetes.", "thirst"),
    # not an imperative frame: dev reading is kept
    ("Sede apenas simbólica.", "thirst"),
    ("Sede antes da guerra era no Porto.", "thirst"),
]
VERB = {"be"}
MARK = {"be": "sêde", "thirst": "sêde", "seat": "séde"}


def _index(sentence):
    words = tokenize(sentence)
    return words, next(i for i, t in enumerate(words) if _strip_edge(t) in ("sede", "Sede"))


@pytest.mark.parametrize("sentence, sense", SENTENCES)
def test_sense(sentence, sense):
    words, i = _index(sentence)
    assert guess_sense(words, i) == sense


@pytest.mark.parametrize("sentence, sense", SENTENCES)
def test_pos_agrees_with_the_sense(sentence, sense):
    words, i = _index(sentence)
    assert guess_pos(words, i) == ("VERB" if sense in VERB else "NOUN")


@pytest.mark.parametrize("lang", ["pt-PT", "pt-BR"])
@pytest.mark.parametrize("sentence, sense", SENTENCES)
def test_mark(sentence, sense, lang):
    out = add_extra_diacritics(sentence, lang)
    word = next(w for w in tokenize(out) if _strip_edge(w).lower() in ("sêde", "séde", "sede"))
    assert _strip_edge(word).lower() == MARK[sense]
