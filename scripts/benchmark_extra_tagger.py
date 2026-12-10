"""Sense accuracy of bifonia with and without a tugatagger POS hint, per tagger system.

A system is ``none`` (no tagger), a tugatagger engine (``rules``, ``brill``) or an
ONNX model folder of ``TigreGotico/tugatagger-models``. Each record of a set is
scored as ``add_extra_diacritics`` scores it: ``guess_sense`` with the
proper-noun flag of the token and the UPOS tag of the sentence.

Per system and set the script writes to ``benchmarks/tagger_models.json``:

* ``sense_acc``: sense accuracy with every tag passed to ``guess_sense``;
* ``sense_acc_filtered``: sense accuracy with the hint as ``add_extra_diacritics`` uses it
  (``_usable_postag``: NOUN, VERB and ADJ tags only, none at a clause start);
* ``tag_acc``: share of records whose tagged UPOS is the POS of the gold sense,
  over the records whose word has senses of more than one POS;
* ``tag_only_acc``: accuracy of the sense that the tag alone picks, over the
  records where the tag picks exactly one sense (``tag_only_n``).

The ``positivo`` set scores the stressed vowel of the target word in the
tugaphone IPA with the tagger passed to bifonia (``--positivo`` names its TSV).

Usage::

    python scripts/benchmark_extra_tagger.py --systems none rules bertimbau-base-ud-bosque-int8
    python scripts/benchmark_extra_tagger.py --systems bilstm-morph-v1-ud-int8 --sample 5000
"""
import argparse
import csv
import functools
import importlib.metadata
import json
import pathlib
import random
import re
import time
from unittest import mock

import bifonia
from bifonia import (_UPOS_NORM, _postags, _usable_postag, add_extra_diacritics, guess_sense,
                    proper_flags, tokenize)
from bifonia.data import POS_SENSES, SENSE_POS

ROOT = pathlib.Path(__file__).parent.parent
MODELS_REPO = "TigreGotico/tugatagger-models"
ENGINES = ("rules", "brill")
SETS = ("test", "sentences", "wild", "positivo")
SPEED_SENTENCES = 200
VERSION_PACKAGES = ("bifonia", "tugatagger", "tugaphone", "orthography2ipa", "o2i-lexicons",
                    "onnxruntime", "numpy")


class CachedTagger:
    """A tagger that stores each sentence's ``(token, UPOS)`` pairs in a JSON file."""

    def __init__(self, tagger, path):
        self.tagger, self.path = tagger, path
        self.tags = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def tag(self, sentence):
        if sentence not in self.tags:
            self.tags[sentence] = [list(p) for p in self.tagger.tag(sentence)]
        return self.tags[sentence]

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.tags, ensure_ascii=False), encoding="utf-8")


def _load_jsonl(path):
    return [json.loads(line) for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def load_records(name, cache_dir, sample):
    if name == "wild":
        local = cache_dir / "wild.jsonl"
        if not local.exists():
            from benchmark_ood import _load_ood
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in _load_ood()), encoding="utf-8")
        return _load_jsonl(local)
    if name == "sentences":
        return _load_jsonl(ROOT / "tests" / "test_sentences.jsonl")
    records = _load_jsonl(ROOT / "hf" / "test.jsonl")
    if sample and sample < len(records):
        records = random.Random(0).sample(records, sample)
    return records


def _hint(record, tagger):
    """Return ``(idx, words, tag)`` for the homograph token of *record*; idx is None when absent."""
    sentence = record["sentence"]
    words = tokenize(sentence)
    idx = next((i for i, w in enumerate(words) if w.strip(".,;:!?-") == record["word"]), None)
    tag = _postags(sentence, tagger)[idx] if tagger and idx is not None else None
    return idx, words, tag


def score_set(records, tagger):
    """Return the sense and tag metrics of *tagger* on *records*."""
    n = hits = hits_filtered = tag_n = tag_hits = tag_none = only_n = only_hits = 0
    for r in records:
        idx, words, tag = _hint(r, tagger)
        if idx is None:
            continue
        n += 1
        sentence = r["sentence"]
        proper = proper_flags(sentence)[idx]
        hits += guess_sense(words, idx, proper=proper, postag=tag) == r["sense"]
        hits_filtered += guess_sense(words, idx, proper=proper, postag=_usable_postag(words, idx, tag)) == r["sense"]
        if not tagger:
            continue
        word_pos = SENSE_POS[r["word"]]
        norm = _UPOS_NORM.get(tag, tag)
        if len(set(word_pos.values())) > 1:
            tag_n += 1
            tag_none += tag is None
            tag_hits += norm == word_pos[r["sense"]]
        cands = POS_SENSES.get(r["word"], {}).get(norm)
        if cands and len(cands) == 1:
            only_n += 1
            only_hits += cands[0] == r["sense"]
    pct = lambda a, b: round(a / b * 100, 2) if b else None
    out = {"n": n, "sense_acc": pct(hits, n)}
    if tagger:
        out.update(sense_acc_filtered=pct(hits_filtered, n), tag_n=tag_n, tag_missing=tag_none, tag_acc=pct(tag_hits, tag_n),
                   tag_only_n=only_n, tag_only_acc=pct(only_hits, only_n))
    return out


VOWELS = "aeiouɛɔɐəɨɪʊæɑɜ"


def _stressed_vowel(tok):
    for mark in ("ˈ", "ˌ"):
        if mark in tok:
            m = re.search("[" + VOWELS + "]", tok.split(mark, 1)[1])
            return m.group(0) if m else None
    groups = re.findall("[" + VOWELS + "]+", tok)
    return groups[0][0] if len(groups) == 1 else None


def positivo_rows(path, tagger, lang="pt-BR"):
    """Yield ``(row, correct)`` for each located row of the Positivo TSV, with *tagger* as bifonia's hint.

    ``correct`` is whether the stressed vowel of the target word in the tugaphone IPA is the gold vowel."""
    import tugaphone.lattice_core as lc
    from orthography2ipa import G2P, Pipeline
    from tugaphone.codeswitch import respell_foreign
    base = lc.pipeline(lang)
    g2p = G2P(lang, pipeline=Pipeline(lexicon=base.lexicon, expand=base.expand,
                                      mark=functools.partial(add_extra_diacritics, lang=lang, tagger=tagger)))
    ipa_of = {}
    for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"):
        s = r["sentence"]
        if s not in ipa_of:
            ipa_of[s] = g2p.transcribe(respell_foreign(s, lang, g2p.pipeline.lexicon)).split()
        ws = [w.lower() for w in re.findall(r"\w+(?:-\w+)*", s)]
        if len(ipa_of[s]) != len(ws):
            continue
        idx = [i for i, w in enumerate(ws) if w == r["target_word"].lower()][int(r["occurrence"]) - 1]
        yield r, _stressed_vowel(ipa_of[s][idx]) == r["gold_vowel"]


def score_positivo(path, tagger, filtered=True):
    """Vowel accuracy on the Positivo set. ``filtered=False`` passes every tag to ``guess_sense``."""
    patch = mock.patch.object(bifonia, "_usable_postag", lambda words, idx, tag: tag) if not filtered \
        else mock.patch.object(bifonia, "_usable_postag", bifonia._usable_postag)
    with patch:
        results = [ok for _, ok in positivo_rows(path, tagger)]
    return {"n": len(results), "sense_acc": round(sum(results) / len(results) * 100, 2)}


def model_size_mb(folder):
    from huggingface_hub import HfApi
    tree = HfApi().list_repo_tree(MODELS_REPO, path_in_repo=folder, recursive=True)
    return round(sum(e.size for e in tree if hasattr(e, "size") and e.size) / 1e6, 1)


def build_tagger(system):
    from tugatagger import TugaTagger
    if system in ENGINES:
        return TugaTagger(engine=system), None
    from huggingface_hub import HfApi
    revision = HfApi().model_info(MODELS_REPO).sha
    return TugaTagger(engine="onnx", model=system, revision=revision), revision


def measure_speed(tagger, sentences):
    tagger.tag(sentences[0])
    start = time.perf_counter()
    for s in sentences:
        tagger.tag(s)
    return round(len(sentences) / (time.perf_counter() - start), 2)


def run_system(system, args, cache_dir):
    result = {"system": system, "versions": {p: importlib.metadata.version(p) for p in VERSION_PACKAGES},
              "threads": args.threads, "sets": {}}
    tagger = cached = None
    if system != "none":
        tagger, revision = build_tagger(system)
        result["revision"] = revision
        result["size_mb"] = model_size_mb(system) if revision else None
        sample = random.Random(0).sample(sorted({r["sentence"] for r in load_records("test", cache_dir, None)}),
                                         SPEED_SENTENCES)
        result["sent_per_s"] = measure_speed(tagger, sample)
        cached = CachedTagger(tagger, cache_dir / "tags" / f"{system}.json")
    else:
        result["size_mb"] = 0
    for name in args.sets:
        if name == "positivo":
            result["sets"][name] = score_positivo(args.positivo, cached, filtered=False)
            if cached:
                result["sets"][name]["sense_acc_filtered"] = score_positivo(args.positivo, cached)["sense_acc"]
        else:
            result["sets"][name] = score_set(load_records(name, cache_dir, args.sample), cached)
        if name == "test" and args.sample:
            result["sets"][name]["sample_seed0"] = args.sample
        if cached:
            cached.save()
        print(system, name, result["sets"][name], flush=True)
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--systems", nargs="+", required=True,
                    help="none, rules, brill or a model folder of " + MODELS_REPO)
    ap.add_argument("--sets", nargs="+", default=list(SETS), choices=SETS)
    ap.add_argument("--sample", type=int, default=None, help="random sample (seed 0) of the test set")
    ap.add_argument("--positivo", type=pathlib.Path, help="TSV of the Positivo set")
    ap.add_argument("--threads", type=int, default=1, help="value of TUGATAGGER_ONNX_THREADS, recorded")
    ap.add_argument("--cache-dir", type=pathlib.Path, default=ROOT / ".bench-cache")
    ap.add_argument("--out", type=pathlib.Path, default=ROOT / "benchmarks" / "tagger_models.json")
    args = ap.parse_args()

    results = json.loads(args.out.read_text(encoding="utf-8")) if args.out.exists() else {}
    for system in args.systems:
        results[system] = run_system(system, args, args.cache_dir)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
