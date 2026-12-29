"""Every count in the dataset docs is the count of the corpus and of the committed split."""
import json
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent.parent


def _read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def _jsonl(path):
    return [json.loads(line) for line in _read(path).splitlines()]


def _counts():
    corpus = _jsonl("bifonia/data/corpus.jsonl")
    per_sense = Counter((r["word"], r["sense"]) for r in corpus)
    roster = _read("bifonia/data/heterophonic_homographs.csv").splitlines()[1:]
    return {
        "total": len(corpus),
        "train": len(_jsonl("hf/train.jsonl")),
        "test": len(_jsonl("hf/test.jsonl")),
        "words": len({r["word"] for r in corpus}),
        "senses": len(per_sense),
        "readings": len(roster),
        "roster_words": len({line.split(",")[0] for line in roster}),
        "median": statistics.median(per_sense.values()),
        "minimum": min(per_sense.values()),
    }


def test_corpus_has_every_roster_word():
    c = _counts()
    assert c["words"] == c["roster_words"]


def test_docs_state_the_counts():
    c = _counts()
    split = f"{c['train']:,} / {c['test']:,}"
    assert f"| Total sentences (`bifonia/data/corpus.jsonl`) | {c['total']:,} |" in _read("docs/dataset.md")
    assert f"| Train / test split (`hf/`) | {split} |" in _read("docs/dataset.md")
    assert f"| Ambiguous words | {c['words']} |" in _read("docs/dataset.md")
    assert f"| Senses with sentences | {c['senses']} of the {c['readings']} in" in _read("docs/dataset.md")
    assert f"| Sentences per sense (median / minimum) | {c['median']:g} / {c['minimum']} |" in _read("docs/dataset.md")
    assert (f"The committed `hf/` split holds {c['train']:,} train and {c['test']:,} test sentences "
            f"over {c['words']} words.") in _read("docs/dataset.md")
    methodology = _read("docs/methodology.md")
    assert f"corpus of {c['total']:,} Portuguese sentences" in methodology
    assert f"| Total sentences (`corpus.jsonl`) | {c['total']:,} |" in methodology
    assert f"| Train / test split (`hf/`) | {split} |" in methodology
    assert f"| Words covered | {c['words']} |" in methodology
    restoration = _read("docs/diacritics_restoration.md")
    assert f"| Total sentences | {c['total']:,} |" in restoration
    assert f"| Train / test split | {split} |" in restoration
    assert f"| Unique ambiguous words | {c['words']} |" in restoration
    readme = _read("hf/README.md")
    assert f"**{c['words']} heterophonic homographs**" in readme
    assert f"`train`: 80% ({c['train']:,} sentences), `test`: 20% ({c['test']:,} sentences)" in readme
    assert f"The {c['words']} words and their {c['readings']} readings" in readme
