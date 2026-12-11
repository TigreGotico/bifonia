"""Write the verb-form word lists of ``bifonia/locale/pt-pt/`` from lemma lists.

Each ``locale/pt-pt/lemmas/<list>.lemmas`` names the lemmas of ``<list>.voc``. The
tugamorph conjugator gives their forms. Run ``python scripts/gen_verb_lists.py`` to
rewrite the lists, or ``--check`` to fail when a committed list differs from its
output. Needs ``tugamorph`` (the ``test`` extra). See ``docs/verb_lists.md``.
"""
import argparse
import csv
import sys
from pathlib import Path

import tugamorph

LOCALE = Path(__file__).resolve().parent.parent / "bifonia" / "locale" / "pt-pt"
SPECS = LOCALE / "lemmas"
ROSTER = LOCALE.parent.parent / "data" / "heterophonic_homographs.csv"
FUNCTION_LISTS = ("function_words", "articles", "ambiguous_preps", "determiners")
REFUSED = SPECS / "refused.txt"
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
    for line in REFUSED.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            form, reason = line.split("#", 1)
            out.setdefault(form.strip(), reason.strip())
    return out


def parse_spec(path):
    """Return (default filter, [(lemma, filter)], [extra terms])."""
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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 when a list differs")
    args = ap.parse_args()
    refused = refused_forms()
    stale = []
    for spec in sorted(SPECS.glob("*.lemmas")):
        name = spec.stem
        terms, kept_out = generate(name, refused)
        text = render(name, terms)
        print(f"{name}: {len(terms)} terms, refused {sorted(kept_out) or '-'}")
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
