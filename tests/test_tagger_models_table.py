"""The tables of docs/tagger_models.md match benchmarks/tagger_models.json."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("tagger_models_table", ROOT / "scripts" / "tagger_models_table.py")
tagger_models_table = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tagger_models_table)


def test_page_tables_match_results():
    results = json.loads(tagger_models_table.RESULTS.read_text(encoding="utf-8"))
    page = tagger_models_table.PAGE.read_text(encoding="utf-8")
    assert tagger_models_table.build_page(page, results) == page


def test_every_system_is_in_the_table():
    results = json.loads(tagger_models_table.RESULTS.read_text(encoding="utf-8"))
    page = tagger_models_table.PAGE.read_text(encoding="utf-8")
    assert all(f"| {system} |" in page for system in results)
