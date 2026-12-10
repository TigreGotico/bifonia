"""Compare ways to combine a tugatagger tag with the rules of bifonia, from cached tags.

The tag caches are the ``tags/<system>.json`` files that ``benchmark_extra_tagger.py``
writes. Each variant maps ``(words, idx, tag)`` to the tag that ``guess_sense`` gets, or
None for no hint. For each system, set and variant the script writes to
``benchmarks/tagger_combination.json``: sense accuracy over all records, over the first
word of a clause and over the other words; the accuracy for gold open readings (stressed
ɛ or ɔ) and gold close readings (e or o); the accuracy per POS of the gold sense. For each
system it also writes the tag accuracy on the first word of a clause and on the other words.

Usage::

    python scripts/benchmark_tagger_combination.py --systems none rules bertimbau-base-ud-bosque-int8 \
        --positivo positivo.tsv --cache-dir ~/tmp/tagger-bench/cache
"""
import argparse
import collections
import csv
import functools
import json
import pathlib
import re
from unittest import mock

import bifonia
from bifonia import _UPOS_NORM, _postags, guess_sense, proper_flags, tokenize
from bifonia.data import HOMOGRAPHS, SENSE_POS
from benchmark_extra_tagger import load_records, positivo_rows

ROOT = pathlib.Path(__file__).parent.parent
SETS = ("test", "sentences", "wild", "positivo")
CLAUSE_END = ".!?:"
CONTENT = ("NOUN", "VERB", "ADJ")


def clause_first(words, idx):
    return idx == 0 or words[idx - 1][-1:] in CLAUSE_END


def _norm(tag):
    return _UPOS_NORM.get(tag, tag)


DET = frozenset("o a os as um uma uns umas me te lhe nos vos".split())


def first_word_rule(words, idx, tag):
    """At a clause start, a NOUN tag counts unless a determiner or clitic follows (1sg verb + object)."""
    if _norm(tag) not in CONTENT:
        return None
    if not clause_first(words, idx) or _norm(tag) == "VERB":
        return tag
    nxt = words[idx + 1] if idx + 1 < len(words) else ""
    return None if nxt in DET else tag


VARIANTS = {
    "content_first_unless_det_next": first_word_rule,
    "all_tags": lambda w, i, t: t,
    "no_tag_at_clause_start": lambda w, i, t: None if clause_first(w, i) else t,
    "content_tags": lambda w, i, t: t if _norm(t) in CONTENT else None,
    "content_not_first": lambda w, i, t: t if _norm(t) in CONTENT and not clause_first(w, i) else None,
    "content_and_adp_not_first": lambda w, i, t: t if _norm(t) in CONTENT + ("ADP",) and not clause_first(w, i) else None,
    "content_not_first_verb_first": lambda w, i, t: (
        t if _norm(t) in CONTENT and (not clause_first(w, i) or _norm(t) == "VERB") else None),
    "noun_verb_not_first": lambda w, i, t: t if _norm(t) in ("NOUN", "VERB") and not clause_first(w, i) else None,
}


def quality(word, sense):
    """open, close or other: the quality of the stressed vowel of the gold reading."""
    m = re.search(r"ˈ[^aeiouɛɔɐəɨɪʊæɑɜ]*([aeiouɛɔɐəɨɪʊæɑɜ])", HOMOGRAPHS[word][sense])
    return {"ɛ": "open", "ɔ": "open", "e": "close", "o": "close"}.get(m.group(1) if m else None, "other")


class CacheTagger:
    def __init__(self, tags):
        self.tags = tags

    def tag(self, sentence):
        return self.tags[sentence]


class Counter:
    """Hits and totals per group name."""

    def __init__(self):
        self.hits, self.total = collections.Counter(), collections.Counter()

    def add(self, groups, ok):
        for g in groups:
            self.total[g] += 1
            self.hits[g] += ok

    def result(self):
        return {g: {"n": self.total[g], "acc": round(self.hits[g] / self.total[g] * 100, 2)} for g in sorted(self.total)}


def score_set(records, tagger):
    counters = {v: Counter() for v in ("no_tag", *VARIANTS)}
    tag_acc = Counter()
    for r in records:
        sentence, word = r["sentence"], r["word"]
        words = tokenize(sentence)
        idx = next((i for i, w in enumerate(words) if w.strip(".,;:!?-") == word), None)
        if idx is None:
            continue
        first = clause_first(words, idx)
        pos = SENSE_POS[word][r["sense"]]
        groups = ["all", "first" if first else "not_first", "class_" + pos, "reading_" + quality(word, r["sense"])]
        if not first:
            groups.append("not_first_" + quality(word, r["sense"]))
        proper = proper_flags(sentence)[idx]
        tag = _postags(sentence, tagger)[idx] if tagger else None
        counters["no_tag"].add(groups, guess_sense(words, idx, proper=proper) == r["sense"])
        for name, f in VARIANTS.items():
            counters[name].add(groups, guess_sense(words, idx, proper=proper, postag=f(words, idx, tag)) == r["sense"])
        if tagger and len(set(SENSE_POS[word].values())) > 1:
            tag_acc.add(["all", "first" if first else "not_first"], _norm(tag) == pos)
    out = {name: c.result() for name, c in counters.items()}
    out["tag_acc"] = tag_acc.result()
    return out


def score_positivo(path, tags):
    rows = list(csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"))
    gold = {}
    for r in rows:
        gold.setdefault(r["sentence"], []).append(r)
    out = {}
    for name, f in {"no_tag": None, **VARIANTS}.items():
        counter = Counter()
        tagger = None if f is None or tags is None else CacheTagger(tags)
        with mock.patch.object(bifonia, "_usable_postag", f or (lambda w, i, t: t)):
            for row, ok in positivo_rows(path, tagger):
                counter.add(["all", "reading_" + ("open" if row["gold_vowel"] in "ɛɔ" else "close")], ok)
        out[name] = counter.result()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--systems", nargs="+", required=True)
    ap.add_argument("--sets", nargs="+", default=list(SETS), choices=SETS)
    ap.add_argument("--positivo", type=pathlib.Path)
    ap.add_argument("--cache-dir", type=pathlib.Path, required=True)
    ap.add_argument("--out", type=pathlib.Path, default=ROOT / "benchmarks" / "tagger_combination.json")
    args = ap.parse_args()
    results = json.loads(args.out.read_text(encoding="utf-8")) if args.out.exists() else {}
    for system in args.systems:
        tags = None if system == "none" else json.loads((args.cache_dir / "tags" / f"{system}.json").read_text(encoding="utf-8"))
        tagger = CacheTagger(tags) if tags else None
        results[system] = {}
        for name in args.sets:
            if name == "positivo":
                results[system][name] = score_positivo(args.positivo, tags)
            else:
                records = [r for r in load_records(name, args.cache_dir, None) if tags is None or r["sentence"] in tags]
                results[system][name] = score_set(records, tagger)
            print(system, name, {v: d.get("all", {}).get("acc") for v, d in results[system][name].items() if v != "tag_acc"},
                  flush=True)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
