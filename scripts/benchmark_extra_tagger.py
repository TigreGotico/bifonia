"""Sense accuracy of bifonia with and without a tugatagger POS hint.

Each record of a set is scored as
``add_extra_diacritics`` scores it: ``guess_sense`` with the proper-noun flag of
the token and, for a tagger engine, the UPOS tag of the sentence.

Usage::

    python scripts/benchmark_extra_tagger.py --set test --engines none rules brill auto
    python scripts/benchmark_extra_tagger.py --set wild      # real sentences, needs network
    python scripts/benchmark_extra_tagger.py --limit 3000
"""
import argparse
import json
import pathlib

from bifonia import _postags, guess_sense, proper_flags, tokenize

ROOT = pathlib.Path(__file__).parent.parent


def _score(records, tagger):
    hits = total = 0
    for r in records:
        sentence = r["sentence"]
        words = tokenize(sentence)
        idx = next((i for i, w in enumerate(words) if w.strip(".,;:!?-") == r["word"]), None)
        if idx is None:
            continue
        postag = _postags(sentence, tagger)[idx] if tagger else None
        sense = guess_sense(words, idx, proper=proper_flags(sentence)[idx], postag=postag)
        hits += sense == r["sense"]
        total += 1
    return total, hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engines", nargs="+", default=["none", "rules", "brill", "auto"])
    ap.add_argument("--set", default="test", choices=["test", "train", "sentences", "wild"],
                    help="hf split, tests/test_sentences.jsonl, or the public wild set")
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()

    if args.set == "wild":
        from benchmark_ood import _load_ood
        records = _load_ood()
    else:
        path = (ROOT / "tests" / "test_sentences.jsonl" if args.set == "sentences"
                else ROOT / "hf" / f"{args.set}.jsonl")
        records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    print(f"set {args.set}: {len(records)} records")
    if args.limit:
        records = records[:args.limit]
    for engine in args.engines:
        tagger = None
        if engine != "none":
            from tugatagger import TugaTagger
            tagger = TugaTagger(engine=engine)
        total, hits = _score(records, tagger)
        print(f"{engine:<6} n={total} correct={hits} accuracy={hits / total * 100:.2f}%")


if __name__ == "__main__":
    main()
