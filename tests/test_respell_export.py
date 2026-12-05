"""The dominant-reading respell fragment (o2i IR v1, section 3.2.1).

The pinned rows come from TigreGotico/bifonia-pt-homographs-wild revision 3f1cdb6:
6,640 sentences, and every one of its 130 rows of acordo, sede, torre and para has
the same sense (bifonia #113 counts the acordo, para and torre rows). The build script
removes the words whose reading is not stable across that set and
TigreGotico/bifonia-pt-homographs-gold revision f1e90dc. The gold set has
41 "like" rows (the verb, [ˈɡɔʃtu]) and 24 "taste" rows (the noun, [ˈɡoʃtu]) of gosto,
and 38 "thirst" rows and 33 "seat" rows of sede.
"""
import csv
import re
import unicodedata

import pytest

import bifonia
from bifonia import respell
from bifonia.data import HOMOGRAPHS


@pytest.fixture(scope="module")
def built():
    return respell.build()


def _rows():
    with respell._CSV.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_each_row_is_a_known_sense_with_consistent_counts():
    rows = _rows()
    for row in rows:
        assert row["sense"] in HOMOGRAPHS[row["word"]]
        assert 0 < int(row["sense_rows"]) <= int(row["word_rows"])
        assert 2 * int(row["sense_rows"]) >= int(row["word_rows"])
    assert sum(int(r["word_rows"]) for r in rows) == 5684
    assert len(rows) == 96


@pytest.mark.parametrize("word, sense, form", [
    ("acordo", "agreement", "acôrdo"), ("torre", "tower", "tôrre"),
])
def test_the_pinned_rows_respell_to_their_form(built, word, sense, form):
    row = next(r for r in _rows() if r["word"] == word)
    assert (row["sense"], row["sense_rows"], row["word_rows"]) == (sense, "130", "130")
    assert respell.apply(built[0], word) == form
    assert respell.apply(built[0], word.upper()) == form


@pytest.mark.parametrize("word", ["gosto", "sede", "olho", "colher", "corte"])
def test_a_word_with_an_unstable_reading_has_no_fixed_reading(built, word):
    """In "eu gosto", gosto is the verb [ˈɡɔʃtu]; the fixed noun reading gôsto is wrong."""
    assert respell.apply(built[0], word) == word
    assert word in built[1]["no-stable-count"]


def test_para_takes_no_mark_and_other_words_pass_through(built):
    fragment, left_out = built
    assert "para" in left_out["unmarked-reading"]
    assert respell.apply(fragment, "Para") == "Para"
    assert respell.apply(fragment, "casa") == "casa"


def test_each_value_is_what_add_extra_diacritics_writes_for_the_dominant_sense(built, monkeypatch):
    senses = respell.dominant()
    words = built[0]["respell"]["words"]
    assert len(words) == 91
    wrong = []
    for word, value in words.items():
        monkeypatch.setattr(bifonia, "guess_sense", lambda *a, s=senses[word], **k: s)
        written = bifonia.add_extra_diacritics(word, "pt-PT", context_free=False)
        if written != value:
            wrong.append((word, value, written))
    assert wrong == []


def test_a_words_row_is_one_lowercase_nfc_token_that_changes(built):
    for key, value in built[0]["respell"]["words"].items():
        assert key == unicodedata.normalize("NFC", key.casefold())
        assert value == unicodedata.normalize("NFC", value.casefold())
        assert key != value and value and not re.search(r"\s", value)


def test_every_homograph_is_exported_or_counted_as_left_out(built):
    fragment, left_out = built
    out = set(left_out["no-stable-count"]) | set(left_out["unmarked-reading"])
    assert set(fragment["respell"]["words"]) | out == set(HOMOGRAPHS)
    assert not set(fragment["respell"]["words"]) & out
    assert fragment["respell"]["rewrite"] == []
    assert any(u.startswith("context-rules: ") for u in fragment["unsupported"])


_VOWELS = "aeiouɐɨɛɔ"


def _stressed_vowel(ipa):
    found = re.search(f"ˈ[^{_VOWELS}]*([{_VOWELS}])", ipa)
    return found and found.group(1)


def test_orthography2ipa_reads_the_vowel_of_the_dominant_sense(built):
    o2i = pytest.importorskip("orthography2ipa")
    g2p = o2i.G2P("pt-PT")
    senses = respell.dominant()
    wrong = [(w, v, g2p.transcribe_word(v)) for w, v in built[0]["respell"]["words"].items()
             if _stressed_vowel(g2p.transcribe_word(v)) != _stressed_vowel(HOMOGRAPHS[w][senses[w]])]
    assert wrong == []


def test_the_fragment_compiles_and_reads_alike_in_orthography2ipa(built):
    compiler = pytest.importorskip("orthography2ipa.ir.compiler")
    if not hasattr(compiler, "merge_respell_fragments"):
        pytest.skip("the installed orthography2ipa has no respell part (o2i#2898)")
    from orthography2ipa.ir import layout
    from orthography2ipa.ir.interpreter import Interpreter

    fragment = built[0]
    interpreter = Interpreter(layout.encode(compiler.build_ir("pt-PT", fragments=[fragment])))
    words = sorted(HOMOGRAPHS) + ["casa"]
    assert [w for w in words if interpreter.respell(w) != respell.apply(fragment, w)] == []


def test_the_file_is_the_output_of_the_build_script_at_3f1cdb6_and_f1e90dc():
    """A changed row needs a rerun of scripts/build_respell_dominant.py and a new hash."""
    import hashlib
    digest = hashlib.sha256(respell._CSV.read_bytes()).hexdigest()
    assert digest == "6b8a3f116eb6ac98c4fce00b4ad3a2654e7425d25013a257c5133490e3328e46"
