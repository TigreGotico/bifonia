# Benchmarks

<!-- agent-hint
covers: the accuracy of each approach and which numbers a command in this repository reproduces
source: `benchmarks/results.json`, `scripts/benchmark_table.py`, `scripts/benchmark_ood.py`, `scripts/benchmark_tagger.py`, `scripts/plot_benchmarks.py`
generated: yes
verify: diff <(python scripts/benchmark_ood.py | grep -oP '^(most-common|rules\(free\)|NB|perceptron|ensemble)\s+\K[0-9.]+(?=%)' | LC_ALL=C xargs printf '%.1f\n' | sort) <(sed -n '/^## Wild set/,/^The ensemble equals/p' docs/benchmarks.md | grep -oP '\| \**\K[0-9.]+(?=%)' | sort)
see: `docs/methodology.md`, `docs/data_quality.md`
-->

Two scripts in `scripts/` measure sense-prediction accuracy. `benchmarks/results.json` holds every score on this page, and `python scripts/benchmark_table.py` writes the tables from that file. The first sections of this page give the output of a command that you can run from a fresh clone. The last section gives results that no script in this repository produces.

## Wild set (real Wikipedia sentences)

```bash
uv pip install --prerelease=allow huggingface_hub
python scripts/benchmark_ood.py
```

The script downloads `test.jsonl` from [`TigreGotico/bifonia-pt-homographs-wild`](https://huggingface.co/datasets/TigreGotico/bifonia-pt-homographs-wild) at revision `7792f26f5fccfce49e87b8d0e0ff0ddd6bf19553` (`HF_REVISION` in the script). The table measures that revision: **6,640 real sentences over 110 words**. Language-model agents labelled these sentences, and later fixes corrected some labels from cited dictionary sources (Priberam, Infopédia). The rules were developed on these sentences, so a score on this set measures regression, not generalisation. It prints one accuracy per approach and a per-word breakdown.

<!-- results:ood -->
| approach | wild-set accuracy (6,640 sentences, 110 words) |
|---|---|
| most-common (corpus-derived majority sense) | 52.7% † |
| Naive-Bayes (all roster words) | 85.1% |
| perceptron (all roster words) | 86.2% |

| approach (continued) | wild-set accuracy (6,640 sentences, 110 words) |
|---|---|
| **rules (no model)** | **93.0%** |
| ensemble (`guess_sense`) | 93.0% |

*In-sample: LLM-labelled, rules tuned on this set.*
<!-- /results:ood -->

The ensemble equals the rules, because the shipped perceptron model routes no word to the model.

The script also scores spaCy (`pt_core_news_lg`) and Stanza (`pt`) when those packages and models are installed. Without them, the script prints 0.00% for those two rows.

† `most-common` comes from the bundled corpus and the synthetic train split, so it picks each word's corpus-majority sense. That sense is often not the dominant sense in the wild set.

### The hybrid ensemble: POS tag for POS-separable, rules for same-POS

The dataset is keyed on **(sense, POS) combos**: each meaning slug carries the set of parts of speech it can realize. A word is **POS-separable** when every POS maps to exactly one reading, so a tagger resolves it. A word is **POS-ambiguous** when one POS carries two readings with different IPA (`sede`, `molho`, `corte`, `forma`, `tola`, `bola`, `cor`, `lobo`, `polo`). A tagger cannot separate those readings by construction.

`guess_sense(words, idx, postag=<tag>)` and `disambiguate(words, idx, postag=<tag>)` fuse any external POS tagger with the rules. The tag decides only when it maps to exactly one sense, and the rules decide otherwise. The package needs no tagger, and the caller supplies the tag. `scripts/benchmark_extra_tagger.py` scores the TugaTagger tags ([Usage](usage.md#measured-effect)). No script scores the spaCy or Stanza hybrid on the balanced sets. The recorded numbers are in [Results without a reproduction command](#results-without-a-reproduction-command).

### Reading these numbers

- bifonia's rule engine is **offline and deterministic, with no model**. Unlike a POS tagger, it disambiguates **same-POS lexical pairs** (`sede` thirst/seat, `corte` cut/court, `forma` mould/shape, `molho` sauce/bundle), where a POS tagger can only fall back to the majority sense.
- **The learned per-word models (Naive-Bayes, perceptron) cover every roster word** but trail the rules on the wild set (85.1% and 86.2% against 93.0%). The rule engine produced the corpus labels, so a model trained on them can at best mimic the rules in-distribution and scores lower on real sentences. The models serve as a full-roster baseline and as the corpus QC engine (see [data_quality.md](data_quality.md)).
- The wild set is encyclopedic and noun-heavy, so one reading dominates most words. A high score on it partly reflects the dominant sense. The balanced sets in the last section test the minority readings.
- For a noun whose other reading is a finite verb form (`gosto`, `peso`, `esboço`), the rules add a small noun prior that one weak verb cue cannot overcome. The prior does not apply at a clause start, after `só`, or in a sentence with a first- or second-person word, where the 1sg verb reading is frequent.

## Synthetic (in-distribution)

```bash
python scripts/benchmark_tagger.py --no-taggers
python scripts/benchmark_tagger.py --word sede
```

The script scores the train, test and full splits of the synthetic corpus, then prints the accuracy per word on the test split. `--word` limits both tables to one word.

<!-- results:synthetic -->
| split | n | rules (free) | most-common | Naive-Bayes | perceptron | ensemble |
|---|---|---|---|---|---|---|
| train | 155,498 | 93.55% | 52.58% | 79.60% | 79.86% | 93.62% |
| test | 38,700 | 93.53% | 52.60% | 79.33% | 79.51% | 93.61% |
| full | 194,198 | 93.55% | 52.58% | 79.54% | 79.79% | 93.62% |

*The Naive-Bayes and perceptron models were trained before the corpus gained 30 words, so they have no model for those words and count them as wrong.*
<!-- /results:synthetic -->

The rule engine labelled the synthetic corpus, except for 30 words whose sentences a judge model labelled. The rules score lower on those words, so the totals above are lower than they are on the other words.

## Why POS-tagging isn't the whole story

The disambiguation axis is **vowel quality** (open ɔ/ɛ vs closed o/e). POS predicts it for noun/verb pairs, but the lexical/same-POS pairs need **meaning** cues, which is why bifonia is meaning-keyed.

The obvious approach is to tag the part of speech and pick the pronunciation from it. This does not work when two readings share a POS. `sede` thirst and seat are both nouns, and `forma` mould and shape are both nouns.

A system can look as if it solves this problem without solving it. Encyclopedic text such as Wikipedia is noun-skewed: one reading dominates and the minority readings barely occur, so a POS tagger that predicts the majority sense scores well on this text. A better test is a sense-balanced set where the minority readings occur. `bifonia-pt-homographs-gold` is that set: 2,233 real sentences over 40 words from OpenSubtitles, Wikipedia and web pages. Language-model agents labelled it, and the rules were developed on it, so it is a regression set, not a held-out set. The results table gives 1,512 sentences (about 68%) on words where one part of speech carries two readings. No script reproduces that count. Counted from the data, 1,327 sentences have a (word, POS) pair with two or more senses, and 1,484 sentences have a word with such a pair ([#173](https://github.com/TigreGotico/bifonia/issues/173)). On the POS-ambiguous readings spaCy reaches 89% and the meaning-keyed rules reach 97%. A tagger has no signal to separate two senses that share a part of speech.

## Results without a reproduction command

No script in this repository produces the numbers in this section, so a fresh clone cannot reproduce them. Each table names the set that it was measured on.

### Balanced real-gold evaluation

[`TigreGotico/bifonia-pt-homographs-gold`](https://huggingface.co/datasets/TigreGotico/bifonia-pt-homographs-gold) is mined from open sources (OpenSubtitles, news/food/health sites, Wikipedia) and labelled by language-model agents. Later fixes corrected some labels from cited dictionary sources (Priberam, Infopédia). No person verified each label. The rules were developed on these sentences, so a score on this set measures regression, not generalisation. It has 2,233 sentences over 40 words. Unlike the encyclopedic wild set it is **sense-balanced**: 1,512 of its sentences (about 68%) are on POS-ambiguous words by the count in the results table, which no script reproduces ([#173](https://github.com/TigreGotico/bifonia/issues/173)), so it tests the minority readings, not only dominant-sense prediction.

<!-- results:realgold -->
| approach | balanced real gold (2,233 sentences, 40 words) | POS-ambiguous subset (n=1,512) |
|---|:---:|:---:|
| most-common | 57.1% | 59% |
| cue-only (wordlists, no POS, no learning) | 60.2% | 64% |
| Yarowsky decision list (trained) | 87.3% | 86% |

| approach (continued) | balanced real gold (2,233 sentences, 40 words) | POS-ambiguous subset (n=1,512) |
|---|:---:|:---:|
| spaCy `pt_core_news_lg` (POS→sense) | 90.6% | 89% |
| logistic regression (numpy, +cues) | 92.2% | 94% |
| **rules (no model)** | **96.1%** | **97%** |
| **hybrid ensemble (POS tag ⊕ rules)** | **96.0%** | **97%** |

*In-sample: LLM-labelled, rules tuned on this set. The POS-ambiguous count of 1,512 comes from no script.*
<!-- /results:realgold -->

![Balanced real gold: accuracy by approach](img/realgold_approaches.png)

Scoring is by **reading** (open/closed IPA), the G2P-relevant target. On the POS-ambiguous core, the meaning rules and the ensemble both hold **97%**, against spaCy's **89%**. Every learned model (decision list, logistic regression) trails the rules on this set, the same corpus-circularity seen elsewhere.

### Wild set with spaCy and the hybrid ensemble

These numbers were measured on 7,119 sentences over 112 words. The published wild set has 6,640 sentences over 110 words, so the rules row here does not match the reproducible table above.

<!-- results:wild_hybrid -->
| approach | wild-set accuracy |
|---|---|
| spaCy `pt_core_news_lg` (POS → sense) | 91.6% |
| rules (no model) | 89.9% |
| hybrid ensemble (POS tag ⊕ rules) | 95.3% |

*In-sample: LLM-labelled, rules tuned on this set. The set has 7,119 sentences, not the published 6,640.*
<!-- /results:wild_hybrid -->

![Wild-set accuracy by approach](img/ood_accuracy.png)

<!-- results:wild_subsets -->
| subset | n | spaCy | rules | **ensemble** |
|---|---|---|---|---|
| POS-separable | 6583 | 94.8% | 89.9% | **95.8%** |
| POS-ambiguous | 536 | **52.6%** | 89.7% | **89.9%** |
| **all** | 7119 | 91.6% | 89.9% | **95.3%** |

*In-sample: LLM-labelled, rules tuned on this set.*
<!-- /results:wild_subsets -->

![Per-subset accuracy: spaCy vs rules vs ensemble](img/ensemble_breakdown.png)

On that set the tagger is strong on POS-separable readings and near chance on POS-ambiguous ones, and the ensemble takes the better of the two on each subset.

### Sense skew and the balanced hard subset

The wild set is **sense-skewed**: Wikipedia is encyclopedic (noun-heavy), so for most words one reading dominates and minority senses barely occur. A fair test is **balanced** (equal senses per word), on words a POS tagger **cannot** separate (same-POS or POS-unreliable readings):

<!-- results:balanced_hard -->
| approach | balanced hard subset (8 words, n=1280) |
|---|---|
| most-common | 50% |
| spaCy `pt_core_news_lg` (POS→sense) | 59% |
| **bifonia rules** | **94%** |

*In-sample: treat these numbers as in-sample, never as held-out or independent. The scored set of these 1,280 sentences is not recorded, so the numbers cannot be checked. No script reproduces the table.*
<!-- /results:balanced_hard -->

![Balanced hard subset: accuracy by approach](img/balanced_hard.png)

Per word (rules): `sede` 88, `forma` 78, `molho` 94, `gosto` 99, `corte` 100, `gozo` 98, `coro` 99, `posto` 94. On the same-POS pairs (`sede`, `molho`, `coro`, `gozo`) spaCy is pinned at about 50% (chance), since it has no POS signal to use, while the meaning-keyed rules resolve them.

### Baselines without a model

`scripts/baselines.py` defines the baselines below as classes behind one `Baseline` protocol, with `load_examples` and `score` helpers. It has no command-line entry point. All the baselines except logistic regression are **pure stdlib**. They were fit on the synthetic train split and scored on a set of real sentences that `results.json` does not name.

<!-- results:baselines -->
| baseline | all words | POS-ambiguous (same-POS) |
|---|---|---|
| most-common (training majority) | 46.5% | 72.0% |
| cue-only (sense-cue registry, no POS, no learning) | 52.6% | 87.5% |
| decision-list (Yarowsky, one-sense-per-collocation) | 89.0% | 86.4% |

| baseline (continued) | all words | POS-ambiguous (same-POS) |
|---|---|---|
| logistic regression (numpy, same features incl. CUE:) | 92.2% | 93.3% |
| **rules (no model)** | **96.2%** | **98.3%** |

*In-sample: treat these numbers as in-sample, never as held-out or independent. The scored set is not recorded, so the numbers cannot be checked. `scripts/baselines.py` holds the baseline classes and score helpers, and no committed command records this run.*
<!-- /results:baselines -->

![Baselines without a model, in-sample](img/baselines.png)

The numpy logistic regression is the strongest *learned* model here. The CUE: features lift it well past the decision list, yet it **still trails the rules** by about 3 to 4 points. With the same cues the rules use, a learned linear model gets close but does not beat them on this set, because the corpus it learns from is itself rule-labelled. The sense-cue registry alone reaches 87.5% on the same-POS words, so the curated cues carry most of the signal before any POS reasoning or learning.

---
[← Methodology](methodology.md) · [Index](index.md) · [Data quality →](data_quality.md)
