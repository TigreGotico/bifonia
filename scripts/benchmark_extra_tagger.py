"""Sense accuracy of bifonia alone and with a tugatagger part-of-speech tag.

Each record is scored as ``add_extra_diacritics`` scores a homograph, with the
proper-noun flag of its token. Three readings per tagger engine:

* ``rules alone``: no tag (``guess_sense``). No engine changes it.
* ``override``: the tag goes to ``guess_sense`` as *postag* for every record.
* ``only where unsure``: the reading of ``add_extra_diacritics(tagger=...)``. The
  tagger is asked only when ``sense_is_sure`` is False.

``asked`` counts the records that used a tag. ``fixed`` and ``broken`` count the
records whose result differs from ``rules alone``.

Usage::

    python scripts/benchmark_extra_tagger.py --out benchmarks/extra_tagger.json
    python scripts/benchmark_extra_tagger.py --sets test --engines rules

The wild set needs ``huggingface_hub``. The ``onnx`` engine needs
``tugatagger[onnx,bert]`` and downloads its model. ``--cache FILE`` keeps the
tags, so that a stopped run continues where it stopped.
"""
import argparse
import json
import pathlib
from importlib.metadata import version

from bifonia import _hinted_sense, _postags, guess_sense, proper_flags, sense_is_sure, tokenize

ROOT = pathlib.Path(__file__).parent.parent


class CachedTagger:
    """A tugatagger engine that tags each sentence once and can keep the tags in a file."""

    def __init__(self, engine: str, cache: pathlib.Path | None):
        self.engine, self.cache, self.tagger, self.tags = engine, cache, None, {}
        if cache and cache.exists():
            for line in cache.read_text(encoding="utf-8").splitlines():
                key, sentence, pairs = json.loads(line)
                if key == engine:
                    self.tags[sentence] = pairs

    def tag(self, sentence: str) -> list:
        if sentence not in self.tags:
            if self.tagger is None:
                from tugatagger import DEFAULT_MODELS, TugaTagger
                model, revision = DEFAULT_MODELS[0] if self.engine == "onnx" else (None, None)
                self.tagger = TugaTagger(engine=self.engine, model=model, revision=revision)
            self.tags[sentence] = [list(pair) for pair in self.tagger.tag(sentence)]
            if self.cache:
                with self.cache.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps([self.engine, sentence, self.tags[sentence]], ensure_ascii=False) + "\n")
        return self.tags[sentence]


def load_records(name: str) -> list:
    if name == "wild":
        from benchmark_ood import _load_ood
        return _load_ood()
    path = ROOT / "tests" / "test_sentences.jsonl" if name == "sentences" else ROOT / "hf" / f"{name}.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def targets(records: list):
    """Yield (record, words, index of the homograph, proper flag) of each scorable record."""
    for record in records:
        words = tokenize(record["sentence"])
        idx = next((i for i, w in enumerate(words) if w.strip(".,;:!?-") == record["word"]), None)
        if idx is not None:
            yield record, words, idx, proper_flags(record["sentence"])[idx]


def counts(right: list) -> dict:
    n = len(right)
    return {"n": n, "right": sum(right), "wrong": n - sum(right),
            "accuracy": round(100 * sum(right) / n, 2) if n else None}


def against(base: list, right: list, asked: int) -> dict:
    return counts(right) | {"asked": asked,
                            "fixed": sum(new and not old for old, new in zip(base, right)),
                            "broken": sum(old and not new for old, new in zip(base, right))}


def score(records: list, taggers: dict) -> dict:
    base, sure = [], []
    runs = {engine: {"override": [], "unsure": [], "asked": 0} for engine in taggers}
    for record, words, idx, proper in targets(records):
        sentence, gold = record["sentence"], record["sense"]
        base.append(guess_sense(words, idx, proper=proper) == gold)
        sure.append(sense_is_sure(words, idx, proper=proper))
        for engine, tagger in taggers.items():
            run, asked = runs[engine], []

            def postags():
                asked.append(True)
                return _postags(sentence, tagger)

            run["unsure"].append(_hinted_sense(words, idx, proper, postags) == gold)
            run["asked"] += bool(asked)
            tag = _postags(sentence, tagger)[idx]
            run["override"].append(guess_sense(words, idx, proper=proper, postag=tag) == gold)
    return {"records": len(records), "scored": len(base),
            "rules alone": counts(base),
            "rules alone where sure": counts([r for r, s in zip(base, sure) if s]),
            "rules alone where unsure": counts([r for r, s in zip(base, sure) if not s]),
            "engines": {engine: {"override": against(base, run["override"], len(base)),
                                 "only where unsure": against(base, run["unsure"], run["asked"])}
                        for engine, run in runs.items()}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", nargs="+", default=["test", "sentences", "wild"],
                    choices=["test", "train", "sentences", "wild"],
                    help="hf split, tests/test_sentences.jsonl, or the public wild set")
    ap.add_argument("--engines", nargs="+", default=["rules", "brill", "onnx"])
    ap.add_argument("--cache", type=pathlib.Path, help="JSONL file that keeps the tags")
    ap.add_argument("--out", type=pathlib.Path, help="write the result JSON here")
    args = ap.parse_args()

    taggers = {engine: CachedTagger(engine, args.cache) for engine in args.engines}
    result = {"command": "python scripts/benchmark_extra_tagger.py --sets "
                         f"{' '.join(args.sets)} --engines {' '.join(args.engines)}"
                         + (f" --out benchmarks/{args.out.name}" if args.out else ""),
              "tugatagger": version("tugatagger"), "sets": {}}
    if "onnx" in taggers:
        from tugatagger import DEFAULT_MODELS
        result["onnx model"] = list(DEFAULT_MODELS[0])
    for name in args.sets:
        result["sets"][name] = entry = score(load_records(name), taggers)
        print(name, json.dumps(entry, ensure_ascii=False), flush=True)
    if args.out:
        args.out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
