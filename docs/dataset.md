# bifonia: Portuguese Homograph Disambiguation Dataset

<!-- agent-hint
covers: the corpus schema, counts, splits and Hub copies
source: `bifonia/data/corpus.jsonl`, `scripts/dataset.py`, `hf/`
generated: no
verify: sed -n '/^\x60\x60\x60python/,/^\x60\x60\x60/p' docs/dataset.md | grep -vP '^\x60{3}' | python -I - && python -m pytest -q tests/test_hf_split.py
see: `docs/data_quality.md`, `docs/methodology.md`
-->

## Overview

A labeled sentence corpus for **heterophonic homograph disambiguation** in European Portuguese. Heterophonic homographs are words spelled identically but pronounced differently depending on their **meaning** (`sense`). Correct disambiguation matters for TTS pipelines.

Example: **"sede"**, its noun senses distinguished only by vowel quality:
- *thirst* (closed e): /ˈsedɨ/, as in "Tenho *sede* depois do exercício."
- *seat / HQ* (open ɛ): /ˈsɛdɨ/, as in "A *sede* da empresa fica em Lisboa."
- *legal_context* (open ɛ): /ˈsɛdɨ/, as in "em *sede* de recurso."

*sede* has a verb sense too: the imperative *be* of *ser* ("Sede bem-vindos.", vós), with the closed-e pronunciation /ˈsedɨ/ of *thirst*.

Example: **"para"**
- *purpose* (ADP, preposition to/for): /ˈpɐɾɐ/, as in "Vou *para* casa."
- *stop* (VERB, parar): /ˈpaɾɐ/, as in "O autocarro *pára*."

The bucket key is the **meaning** (`sense`), not part of speech. Each record also carries a `pos` attribute, the dominant grammatical reading of that sense, which is descriptive only and may repeat across senses of the same word (the three noun senses of `sede` are `NOUN`; its imperative sense `be` is `VERB`).

---

## Statistics

| Metric | Value |
|--------|-------|
| Total sentences (`bifonia/data/corpus.jsonl`) | 194,198 |
| Train / test split (`hf/`) | 155,498 / 38,700 |
| Ambiguous words | 162 |
| Senses with sentences | 350 of the 363 in `heterophonic_homographs.csv` |
| Sentences per sense (median / minimum) | 569 / 1 |
| POS attributes | NOUN, VERB, ADP, ADJ, ADV, and the pairs NOUN\|VERB and ADJ\|NOUN |
| Language | European Portuguese (pt-PT) |
| License | Apache-2.0 for the sentences. The `ipa` values from Infopédia have the label [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) ([notice](../bifonia/data/LICENSE.infopedia)) |

`python scripts/dataset.py --out <dir>` prints the corpus totals. The snippet under [Usage](#usage) prints the sentence count of each sense of a word.

---

## Schema

`bifonia/data/corpus.jsonl` is the single source of truth: one JSON record per line.

| Field | Type | Description |
|-------|------|-------------|
| `word` | str | The ambiguous word (lowercase, no diacritics) |
| `sense` | str | Meaning slug, the label to predict (e.g. `thirst`, `seat`) |
| `pos` | str | Descriptive UPOS attribute of that sense: NOUN, VERB, ADP, ADJ or ADV, or two of them joined by `\|` (`NOUN\|VERB`, `ADJ\|NOUN`) |
| `ipa` | str | IPA transcription this `(word, sense)` reading carries |
| `sentence` | str | Full sentence context using the plain (undiacritized) word form |

`bifonia/data/heterophonic_homographs.csv` carries the per-reading IPA table with columns `word,sense,pos,ipa,source,status` (one row per `(word, sense)`).

### Roster sources

Each row of `heterophonic_homographs.csv` names the source of its IPA in the `source` column, and the strength of that source in the `status` column. When a row has more than one source, the `source` column separates them with ` ; `.

| Status | Meaning | Form of `source` |
| :--- | :--- | :--- |
| `sourced` | A trusted, pinned dataset or a saved dictionary page gives the vowel. | `infopedia-pt-heterophones@<sha>: <url>`, a Priberam page in the papers library followed by its vowel mark (`…/priberam_solto.html\|ô\|`), or `Miro (native speaker) ruling`. A Priberam page that gives two vowels adds the part `variable ó/ô`. |
| `scraped` | An Infopédia page gives the IPA, but no pinned or saved copy of the page exists. | the Infopédia URL |
| `rule` | A cited general rule gives the vowel. | the citation |
| `unsourced` | No source gives the vowel for this sense. | `none` |

The dataset source is the Hugging Face dataset `TigreGotico/infopedia-pt-heterophones`, pinned to one commit. A verb row in that dataset cites the page of its lemma (`soltar` for the verb reading of *solto*). A Priberam mark is the closed or open vowel mark of the dictionary entry that covers the sense, for example `|ô|` in the entry for *solto* (adjective).

`tests/test_roster_sources.py` refuses a row with an empty source or an unknown status, and it fixes the count of each status. To change a status, change the count in that test too.


---

## ML tasks

This dataset supports:

1. **Sense disambiguation**: predict the `sense` of an ambiguous word given its sentence context. Input: `(sentence, word, word_index)`. Output: `sense` (or `ipa`).
2. **TTS pronunciation prediction**: given a sentence, predict the IPA of each ambiguous word. `bifonia` ships both a corpus-free rule engine and corpus-trained learned models (Naive-Bayes and an averaged perceptron) trained from this corpus. See `docs/methodology.md` for the accuracy comparison on a synthetic split and on a real-text wild set.
3. **Portuguese sense disambiguation**: a targeted sub-task for the 162 homograph types in the roster.

---

## Splits

`python scripts/dataset.py --hf` generates stratified 80/20 train/test splits under `hf/`:

```
hf/
  train.jsonl   # 80% per (word, sense) stratum
  test.jsonl    # 20% per (word, sense) stratum
```

Sentences are shuffled and stratified per `(word, sense)` with a fixed seed, so train and test are independently and identically distributed. A sentence that the committed split holds keeps its side when the corpus grows, so a model trained on an earlier train set never sees a test sentence of a later release. This property matters for downstream consumers such as a BiLSTM sense classifier.

---

## Usage

```python
from bifonia.corpus import CORPUS, iter_records

# Iterate all labeled sentences
for word, sense, sentence in iter_records():
    print(word, sense, sentence[:60])

# Access by word
for sense, sentences in CORPUS["sede"].items():
    print(f"sede/{sense}: {len(sentences)} sentences")
```

Disambiguation:
```python
from bifonia import tokenize, is_ambiguous, guess_sense, disambiguate

words = tokenize("A sede de conhecimento move-nos.")
for i, w in enumerate(words):
    if is_ambiguous(w):
        print(f"{w} → {guess_sense(words, i)} → [{disambiguate(words, i)}]")
# sede → thirst → [ˈsedɨ]
```

---

## Hugging Face datasets

Three datasets on the Hub. Each record has the fields `word`, `sense`, `pos`, `ipa` and `sentence`:

- [`TigreGotico/bifonia-pt-homographs`](https://huggingface.co/datasets/TigreGotico/bifonia-pt-homographs): the synthetic split for training and synthetic evaluation. The Hub copy holds 124,519 train and 30,987 test sentences over 132 words. The committed `hf/` split holds 155,498 train and 38,700 test sentences over 162 words. It is a different split. The dataset adds the `diacritized` and `diacritized_sentence` fields.
- [`TigreGotico/bifonia-pt-homographs-wild`](https://huggingface.co/datasets/TigreGotico/bifonia-pt-homographs-wild): 6,640 real Wikipedia and web sentences over 110 words, labelled by language-model agents, some labels corrected from cited dictionary sources (Priberam, Infopédia). The rules were developed on these sentences, so it is a regression set, not a held-out set. Licensed CC-BY-SA-4.0. `scripts/benchmark_ood.py` evaluates against it.
- [`TigreGotico/bifonia-pt-homographs-gold`](https://huggingface.co/datasets/TigreGotico/bifonia-pt-homographs-gold): 2,233 real, sense-balanced sentences over 40 words, with a `source` field. Language-model agents labelled the sentences, and some labels were corrected from cited dictionary sources (Priberam, Infopédia). The rules were developed on these sentences, so it is a regression set, not a held-out set. No script in this repository evaluates against it.

After generating splits, push the synthetic dataset:

```bash
python scripts/dataset.py --hf --out .

# Then push to HF Hub (requires huggingface-cli login):
huggingface-cli upload TigreGotico/bifonia-pt-homographs hf/ --repo-type dataset
```

---

## Citation

```bibtex
@misc{bifonia,
  title  = {bifonia: Portuguese Heterophonic Homograph Disambiguation},
  author = {JarbasAI / TigreGotico},
  url    = {https://github.com/TigreGotico/bifonia},
  license = {Apache-2.0 AND CC-BY-NC-SA-4.0},
}
```

---
[← Data quality](data_quality.md) · [Index](index.md) · [Diacritics restoration →](diacritics_restoration.md)
