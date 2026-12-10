"""merge_staged: the rules filter is the default; a judged merge keeps every sentence."""
import importlib.util
import json
from pathlib import Path

_SCRIPT = Path(__file__).parent.parent / "scripts" / "corpus_gen.py"
THIRST = "Depois da corrida, tenho muita sede de água fresca."
SEAT = "A sede da empresa fica agora numa rua de Lisboa."


def _merge(tmp_path, monkeypatch, sentence, **kwargs):
    spec = importlib.util.spec_from_file_location("corpus_gen", _SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    corpus = tmp_path / "corpus.jsonl"
    corpus.write_text("", encoding="utf-8")
    monkeypatch.setattr(module, "_CORPUS_JSONL", corpus)
    staged = tmp_path / "sede__thirst.txt"
    staged.write_text(sentence + "\n", encoding="utf-8")
    result = module.merge_staged(staged, **kwargs)
    return result, [json.loads(l) for l in corpus.read_text(encoding="utf-8").splitlines()]


def test_rules_filter_rejects_a_sentence_that_the_rules_read_differently(tmp_path, monkeypatch):
    result, rows = _merge(tmp_path, monkeypatch, SEAT)
    assert (result, rows) == ((0, 1), [])


def test_judged_merge_keeps_it_and_counts_the_disagreement(tmp_path, monkeypatch):
    result, rows = _merge(tmp_path, monkeypatch, SEAT, rules_filter=False)
    assert result == (1, 1)
    assert [(r["word"], r["sense"], r["pos"], r["ipa"], r["sentence"]) for r in rows] == [
        ("sede", "thirst", "NOUN", "ˈsedɨ", SEAT)]


def test_both_paths_admit_a_sentence_that_the_rules_read_as_the_sense(tmp_path, monkeypatch):
    for kwargs in ({}, {"rules_filter": False}):
        result, rows = _merge(tmp_path, monkeypatch, THIRST, **kwargs)
        assert (result, len(rows)) == ((1, 0), 1)
