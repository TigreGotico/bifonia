"""The score tables of docs/benchmarks.md and docs/index.md match benchmarks/results.json."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("benchmark_table", ROOT / "scripts" / "benchmark_table.py")
benchmark_table = importlib.util.module_from_spec(spec)
spec.loader.exec_module(benchmark_table)


RESULTS = json.loads((ROOT / "benchmarks" / "results.json").read_text(encoding="utf-8"))


def test_page_tables_match_results():
    for path in benchmark_table.PAGES:
        page = path.read_text(encoding="utf-8")
        assert benchmark_table.build_page(page, RESULTS) == page, path.name


def test_every_results_table_is_on_a_page():
    on_pages = [m.group(2) for path in benchmark_table.PAGES
                for m in benchmark_table.BLOCK.finditer(path.read_text(encoding="utf-8"))]
    assert sorted(on_pages) == sorted(RESULTS["tables"])


def test_the_support_table_reads_the_rules_scores():
    page = (ROOT / "docs" / "index.md").read_text(encoding="utf-8")
    assert "| 96.1% (gold), 93.0% (wild) |" in page


def test_rules_ood_score():
    results = json.loads((ROOT / "benchmarks" / "results.json").read_text(encoding="utf-8"))
    rules = next(r for r in results["tables"]["ood"]["rows"] if r["label"] == "rules (no model)")
    assert rules["scores"] == [93.0]


def test_every_gold_and_wild_table_says_in_sample():
    for name in ["ood", "realgold", "wild_hybrid", "wild_subsets", "balanced_hard", "baselines", "support"]:
        assert "in-sample" in RESULTS["tables"][name]["note"].lower(), name


SUPPORT_LABELS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL", "da-DK", "kab", "hi-IN",
                  "bn-IN", "mwr", "pt-UY", "pt-AO, pt-MZ, pt-CV, pt-GW, pt-ST, pt-TL, pt-MO"]
FALLBACK_LECTS = SUPPORT_LABELS[-1].split(", ")
UNSUPPORTED = SUPPORT_LABELS[2:12]


def _support_rows():
    return {r["label"]: r for r in RESULTS["tables"]["support"]["rows"]}


def test_support_table_has_one_row_per_docs_standard_language_in_order():
    assert list(_support_rows()) == SUPPORT_LABELS
    page = (ROOT / "docs" / "index.md").read_text(encoding="utf-8")
    rendered = [line.split(" | ")[0].removeprefix("| ") for line in page.splitlines()
                if line.startswith("| ") and line.split(" | ")[0].removeprefix("| ") in SUPPORT_LABELS]
    assert rendered == SUPPORT_LABELS


def test_support_rows_for_pt_lects_match_the_code():
    import bifonia
    from bifonia.data import context_free_marks, lect_overrides
    rows = _support_rows()
    assert lect_overrides("pt-PT") == {} and context_free_marks("pt-PT")
    assert lect_overrides("pt-BR") and context_free_marks("pt-BR")
    assert lect_overrides("pt-UY") == lect_overrides("pt-BR")
    assert context_free_marks("pt-UY") == {}
    assert "pt-BR rows" in rows["pt-UY"]["scores"][0]
    for lect in FALLBACK_LECTS:
        assert lect_overrides(lect) == {} and context_free_marks(lect) == {}, lect
        assert bifonia.add_extra_diacritics("Ele soma os números.", lang=lect) == \
            bifonia.add_extra_diacritics("Ele soma os números.", lang="pt-PT"), lect
    assert "fallback" in rows[SUPPORT_LABELS[-1]]["scores"][0]


def test_unsupported_support_rows_raise():
    import pytest
    import bifonia
    rows = _support_rows()
    for tag in UNSUPPORTED:
        assert rows[tag]["scores"][0].startswith("not supported"), tag
        with pytest.raises(ValueError):
            bifonia.add_extra_diacritics("Ele soma os números.", lang=tag)
