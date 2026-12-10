# bifonia: agent guide

<!-- agent-hint
covers: what the repository holds, how to set it up and test it, and the rules its docs and tests state
source: `pyproject.toml`, `bifonia/`, `tests/`, `.github/workflows/build-tests.yml`
generated: no
verify: python -m pytest -q tests
see: `docs/index.md`, `README.md`
-->

bifonia picks the reading of a European-Portuguese heterophonic homograph from its sentence context. It returns the meaning slug, the IPA, or the sentence with a disambiguating diacritic. It reads Portuguese only and has no runtime dependencies.

## Repository map

| path | contents |
|---|---|
| `bifonia/__init__.py` | public API: `tokenize`, `is_ambiguous`, `guess_sense`, `guess_pos`, `disambiguate`, `add_extra_diacritics`, `proper_flags` |
| `bifonia/scoring.py` | the rule engine entry: `guess_pos`, with the ADP and ADJ context scores |
| `bifonia/noun_rules.py`, `bifonia/verb_rules.py` | the NOUN and VERB context scores |
| `bifonia/senses.py` | `resolve_sense`: narrows the POS to a meaning slug |
| `bifonia/context.py` | the wordlists and token-window tests that the rule modules share |
| `bifonia/cues.py` | the `SENSE_CUES` registry that the rules and the model features share |
| `bifonia/features.py`, `bifonia/model.py` | features and inference for the learned NB / perceptron models |
| `bifonia/data/` | `heterophonic_homographs.csv` (roster and IPA), `corpus.jsonl`, `lect_overrides.csv`, `context_free_marks.csv`, model JSON |
| `bifonia/locale/pt-pt/*.voc` | context and meaning wordlists |
| `scripts/` | `train.py`, `dataset.py`, `benchmark_tagger.py`, `benchmark_extra_tagger.py`, `benchmark_tagger_combination.py`, `tagger_models_table.py`, `benchmark_ood.py`, `baselines.py` |
| `hf/` | the train and test split published as `TigreGotico/bifonia-pt-homographs` |
| `tests/` | pytest suite. `test_sentences.jsonl` is also the behavioural set for the route gate |
| `docs/` | reference pages. [docs/index.md](docs/index.md) lists them in reading order |

## Setup

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
```

## Test

```bash
.venv/bin/python -m pytest tests
```

CI runs the same suite on Python 3.11 to 3.14 (`.github/workflows/build-tests.yml`).

## Rules the repository docs state

- Keep bifonia free of runtime dependencies (`pyproject.toml`, `docs/usage.md`). Language tags are read with the standard library (`bifonia/vocab.py`). Evaluation code that needs numpy, spaCy or Hugging Face stays in `scripts/`.
- Take pronunciations from Infopédia (`docs/lects.md`, `docs/word_references.md`). `bifonia/data/infopedia_pt.csv` holds the extracted entries. `scripts/rebuild_infopedia.py` builds that file. It needs the `pyinfopedia` client and a FlareSolverr service (`--flaresolverr URL`), because Infopédia refuses plain scripted requests.
- `bifonia/data/corpus.jsonl` is the single source of truth for the corpus (`docs/dataset.md`). Regenerate `hf/` with `python scripts/dataset.py --hf` after a corpus change.
- `scripts/train.py` trains only on `hf/train.jsonl`, never on the test split (`docs/methodology.md`).
- Give every row of `bifonia/data/lect_overrides.csv` a source in its `source` column (`docs/lects.md`).
- `bifonia/data/context_free_marks.csv` is the source of truth; no script builds it. Edit it by hand, sorted by `word`. A row needs a norm source, one reading of the bare form in the transcriptions of its lect, and an orthography2ipa gain for each lect code it names (`docs/context_free_marks.md`).
- To add a same-POS word to the cue resolver, add its `.voc` wordlists and one `SENSE_CUES` entry in `bifonia/cues.py` (`bifonia/cues.py` docstring).
- The release workflow sets `bifonia/version.py` from the conventional-commit titles of merged pull requests (`.github/workflows/release_workflow.yml`).

## Before you push

1. Run the full test suite.
2. If you change an output that a page states, rerun the page's `verify` command from its agent-hint.
3. If you add a docs page, list it in `docs/index.md`, give it an `agent-hint` comment after its H1, and add a footer with the index, previous and next links.
