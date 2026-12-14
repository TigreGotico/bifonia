"""Count, for each generated plural form, how the corpus sentences that hold it get their sense.

A sentence is in one of three groups: a second-person frame (the verb sense), evidence (a rule,
a cue or the model chose a sense of the singular), or no evidence (the plural takes its default).
``--dump FILE`` writes the sentences without evidence as JSON lines, for a hand read.
Usage: ``python scripts/plural_evidence.py [--dump FILE]``.
"""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import bifonia
from bifonia import _rule_evidence, guess_sense, tokenize
from bifonia.senses import court_cue, mould_plural_cue
from bifonia.data import PLURAL_OF, PLURAL_DEFAULT, PLURAL_VERB_ONLY, HOMOGRAPHS
from bifonia.plurals import governing_gender, second_person, singular_context

CORPUS = Path(__file__).resolve().parent.parent / "bifonia" / "data" / "corpus.jsonl"


def classify(words, idx, base):
    """Return (group, sense of the rules); the group is "frame", "evidence" or "none"."""
    if second_person(words, idx):
        return "frame", bifonia.PLURAL_VERB.get(base)
    singular = PLURAL_OF[base]
    if base == "cortes":
        gender = governing_gender(words, idx)
        if gender or court_cue(words, idx):
            return "evidence", "cut" if gender == "m" else "court"
    if base == "formas" and mould_plural_cue(words, idx):
        return "evidence", "mould"
    copy = singular_context(words, idx, singular)
    sense = guess_sense(copy, idx)
    if (base, sense) in PLURAL_VERB_ONLY or sense not in HOMOGRAPHS[base]:
        return "none", sense
    return ("evidence" if _rule_evidence(copy, idx, singular, False) else "none"), sense


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dump", help="write the rows without evidence here")
    args = ap.parse_args()
    table = defaultdict(Counter)
    dump = []
    total = 0
    for line in CORPUS.open(encoding="utf-8"):
        row = json.loads(line)
        words = tokenize(row["sentence"])
        for idx, token in enumerate(words):
            base = token.strip(".,;:!?")
            if base in PLURAL_OF:
                total += 1
                group, sense = classify(words, idx, base)
                table[base][(group, sense)] += 1
                if group == "none":
                    dump.append({"form": base, "rules_sense": sense, "sentence": row["sentence"]})
    for base in sorted(table):
        groups = Counter()
        for (group, _), n in table[base].items():
            groups[group] += n
        senses = {f"{g}:{s}": n for (g, s), n in sorted(table[base].items(), key=str)}
        print(base, dict(groups), senses)
    print(f"{total} tokens, {len(dump)} without evidence; defaults: {PLURAL_DEFAULT}")
    if args.dump:
        Path(args.dump).write_text("".join(json.dumps(d, ensure_ascii=False) + "\n" for d in dump),
                                   encoding="utf-8")


if __name__ == "__main__":
    main()
