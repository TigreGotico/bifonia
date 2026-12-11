"""Write the verb-form word lists of ``bifonia/locale/pt-pt/`` from lemma lists.

Each ``locale/pt-pt/lemmas/<list>.lemmas`` names the lemmas of ``<list>.voc``. The
tugamorph conjugator gives their forms. Run ``python scripts/gen_verb_lists.py`` to
rewrite the lists, or ``--check`` to fail when a committed list differs from its
output. ``--refresh`` rewrites ``lemmas/nominal.txt``, the forms that read as nouns or
adjectives. Needs ``tugamorph`` (the ``test`` extra). See ``docs/verb_lists.md``.
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

import tugamorph

LOCALE = Path(__file__).resolve().parent.parent / "bifonia" / "locale" / "pt-pt"
SPECS = LOCALE / "lemmas"
ROSTER = LOCALE.parent.parent / "data" / "heterophonic_homographs.csv"
FUNCTION_LISTS = ("function_words", "articles", "ambiguous_preps", "determiners")
REFUSED = SPECS / "refused.txt"
NOMINAL = SPECS / "nominal.txt"
CORPUS = LOCALE.parent.parent / "data" / "corpus.jsonl"
# A word after one of these is a noun or an adjective. "ao" is out: "ao chegar" is a verb.
DETERMINERS = frozenset(
    "o os as um uma uns umas do dos da das no nos na nas pelo pelos pela pelas à às "
    "dum duma num numa este esta esse essa estes estas esses essas aquele aquela "
    "deste desta desse dessa neste nesta nesse nessa meu minha meus minhas seu sua "
    "seus suas nosso nossa teu tua cada algum alguma alguns algumas muito muita "
    "muitos muitas todo toda todos todas".split())
MIN_AFTER_DETERMINER = 3
MIN_SHARE = 0.15
VARIETY = "pt-PT"
NON_FINITE = {"participle", "gerund"}


def read_terms(path):
    return [t.split("#")[0].strip() for t in path.read_text(encoding="utf-8").splitlines()
            if t.split("#")[0].strip()]


def refused_forms():
    """Map each form that generation never adds to the reason."""
    out = {}
    with ROSTER.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            out[row["word"].lower()] = "roster word"
    for name in FUNCTION_LISTS:
        for term in read_terms(LOCALE / f"{name}.voc"):
            out.setdefault(term, f"{name}.voc")
    for path in (REFUSED, NOMINAL):
        for form, reason in read_reasons(path).items():
            out.setdefault(form, reason)
    return out


def read_reasons(path):
    """Read ``form<TAB># reason`` lines into a dict."""
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            form, reason = line.split("#", 1)
            out[form.strip()] = reason.strip()
    return out


def corpus_counts():
    """Return (Counter of words after a determiner, Counter of all words) of the corpus."""
    after, total = Counter(), Counter()
    with CORPUS.open(encoding="utf-8") as f:
        for line in f:
            words = re.findall(r"[\wçãõáéíóúâêôà-]+", json.loads(line)["sentence"].lower())
            total.update(words)
            after.update(w for prev, w in zip(words, words[1:]) if prev in DETERMINERS)
    return after, total


def nominal_forms(forms):
    """Map each form to the reason why it reads as a noun, an adjective or a function word.

    Three sources: the noun tables of tugamorph, the closed-class readings of its UD
    function-word table, and the corpus, where a form (or its singular or masculine)
    follows a determiner in at least 15% of its uses and at least three times.
    """
    data = Path(tugamorph.__file__).parent / "data"
    nouns = {w for e in json.loads((data / "noun_gender.json").read_text(encoding="utf-8"))["exceptions"]
             for w in e["words"]}
    nouns |= set(json.loads((data / "noun_gender_ud.json").read_text(encoding="utf-8"))["entries"])
    closed = {w: r for w, r in json.loads((data / "function_words.json").read_text(
        encoding="utf-8"))["words"].items() if any(pos not in ("VERB", "AUX") for pos, _ in r)}
    after, total = corpus_counts()
    out = {}
    for form in sorted(forms):
        bases = [form] + [b for b in (*tugamorph.singular_candidates(form),
                                      tugamorph.masculine(form, None)) if b != form]
        for base in bases:
            via = "" if base == form else f"singular or masculine {base}: "
            if base in nouns:
                out[form] = f"{via}noun table of tugamorph"
            elif after[base] >= MIN_AFTER_DETERMINER and after[base] >= MIN_SHARE * total[base]:
                out[form] = f"{via}after a determiner {after[base]} of {total[base]} times in the corpus"
            if form in out:
                break
        if form not in out and form in closed:
            out[form] = "closed-class word of the UD function-word table"
    return out


def parse_spec(path):
    """Return ([(lemma, filter)], [extra terms])."""
    default, lemmas, extras, in_extra = "finite", [], [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# default:"):
            default = line.split(":", 1)[1].strip()
        elif line.strip() == "# extra":
            in_extra = True
        elif not line.strip() or line.startswith("#"):
            continue
        elif in_extra:
            extras.append(line.split("#")[0].strip())
        else:
            lemma, _, flt = line.partition("\t")
            lemmas.append((lemma.strip(), flt.strip() or default))
    return lemmas, extras


def selected(cells, flt):
    """Return the forms of the cells that the filter keeps.

    The filter is a comma list of items. ``finite`` is every tense but the participle
    and the gerund. A tense name keeps its cells. ``<tense> <cell>`` keeps
    one cell (``pres_ind 1sg``, ``participle msg``), and ``* <cell>`` keeps that cell of
    every tense. An item that
    starts with ``-`` removes its cells from the result.
    """
    keep = set()
    for item in (i.strip() for i in flt.split(",")):
        drop = item.startswith("-")
        tense, _, cell = item.lstrip("-").partition(" ")
        hit = {key for key in cells
               if (tense == "finite" and key[0] not in NON_FINITE)
               or (cell and tense in ("*", key[0]) and f"{key[1] or ''}{key[2]}" == cell)
               or (not cell and tense == key[0])}
        keep = keep - hit if drop else keep | hit
    return {form for key in keep for form in cells[key]}


def generate(name, refused):
    """Return (sorted terms, {refused form: reason}) of the list ``name``."""
    lemmas, extras = parse_spec(SPECS / f"{name}.lemmas")
    forms, kept_out = set(), {}
    for lemma, flt in lemmas:
        for form in selected(tugamorph.conjugate(lemma, VARIETY), flt):
            if form in refused and form not in extras:
                kept_out[form] = refused[form]
            else:
                forms.add(form)
    return sorted(forms | set(extras)), kept_out


def render(name, terms):
    voc = LOCALE / f"{name}.voc"
    lines = voc.read_text(encoding="utf-8").splitlines(keepends=True)
    head = 0
    while head < len(lines) and (not lines[head].strip() or lines[head].startswith("#")):
        head += 1
    return "".join(lines[:head]) + "".join(f"{t}\n" for t in terms)


def all_forms():
    """Return every form that a spec selects, before any refusal."""
    forms = set()
    for spec in SPECS.glob("*.lemmas"):
        for lemma, flt in parse_spec(spec)[0]:
            forms |= selected(tugamorph.conjugate(lemma, VARIETY), flt)
    return forms


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 when a list differs")
    ap.add_argument("--refresh", action="store_true", help="rewrite lemmas/nominal.txt")
    args = ap.parse_args()
    if args.refresh:
        found = nominal_forms(all_forms())
        head = "".join(l for l in NOMINAL.read_text(encoding="utf-8").splitlines(keepends=True)
                       if l.startswith("#"))
        NOMINAL.write_text(head + "".join(f"{f}\t# {r}\n" for f, r in sorted(found.items())),
                           encoding="utf-8")
        print(f"nominal.txt: {len(found)} of {len(all_forms())} forms")
        return 0
    refused = refused_forms()
    nominal, listed = read_reasons(NOMINAL), read_reasons(REFUSED)
    stale = []
    for spec in sorted(SPECS.glob("*.lemmas")):
        name = spec.stem
        terms, kept_out = generate(name, refused)
        text = render(name, terms)
        lexicon = sum(f in nominal for f in kept_out)
        by_hand = sum(f in listed and f not in nominal for f in kept_out)
        print(f"{name}: {len(terms)} terms; refused {len(kept_out)}: lexicon {lexicon}, "
              f"refused.txt {by_hand}, roster or function word "
              f"{len(kept_out) - lexicon - by_hand}")
        if (LOCALE / f"{name}.voc").read_text(encoding="utf-8") != text:
            stale.append(name)
            if not args.check:
                (LOCALE / f"{name}.voc").write_text(text, encoding="utf-8")
    if args.check and stale:
        print("differs from the lemma lists:", ", ".join(stale), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
