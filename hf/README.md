---
license: apache-2.0
language:
- pt
task_categories:
- token-classification
tags:
- portuguese
- european-portuguese
- pos-tagging
- homographs
- grapheme-to-phoneme
- text-to-speech
- ipa
pretty_name: bifonia — Portuguese Heterophonic Homographs
size_categories:
- 100K<n<1M
configs:
- config_name: default
  data_files:
  - split: train
    path: train.jsonl
  - split: test
    path: test.jsonl
- config_name: upos
  data_files:
  - split: train
    path: upos/train.jsonl
  - split: test
    path: upos/test.jsonl
---

# bifonia: Portuguese Heterophonic Homograph Disambiguation

Labelled European-Portuguese (pt-PT) sentences for **162 heterophonic homographs**:
words with identical spelling whose pronunciation (IPA) depends on part of speech
or meaning, e.g. `para` (preposition `ˈpɐɾɐ` vs verb `ˈpaɾɐ`), `molho`
(sauce `ˈmoʎu` vs bundle `ˈmɔʎu`), `corte` (royal court `ˈkoɾtɨ` vs cut `ˈkɔɾtɨ`).

Useful for grapheme-to-phoneme / TTS front-ends and for POS disambiguation.

## Schema

| field | description |
|-------|-------------|
| `word` | the ambiguous headword |
| `sense` | the **meaning** slug that selects the IPA (e.g. `thirst` / `seat`, `mould` / `shape`), the bucket key |
| `pos` | descriptive part of speech of this reading (`NOUN` / `VERB` / `ADP` / `ADJ` / `ADV`); may repeat across senses |
| `ipa` | European-Portuguese transcription of `word` in this reading |
| `sentence` | a natural sentence using `word` in that meaning |
| `diacritized` | `word` with the disambiguating diacritic restored (acute = open vowel, circumflex = closed): `sêde`/`séde`, `fôrma`/`fórma` |
| `diacritized_sentence` | the sentence with that diacritic restored on `word`, the target for a diacritics-restoration model |

The reading is keyed on **meaning, not POS**: two senses can share a part of
speech (`sede` thirst and seat are both nouns, distinguished only by their open/
closed vowel), so `sense`, not `pos`, is the label a model should predict.

## Splits

- `train`: 80% (155,498 sentences), `test`: 20% (38,700 sentences)
- shuffled and stratified per `(word, sense)` with a fixed seed, so each bucket
  is represented i.i.d. in both splits (no tail/ordering skew).

## Construction & validation

Coding-agent CLIs generated the sentences, one intended sense per sentence
(`scripts/corpus_gen.py`). The bifonia rule engine filters admission: a sentence
enters the corpus only when the rule engine reads the target word as the intended
sense. Language-model agents reviewed flagged lines (see `docs/data_quality.md`).
No person verified each label. The Naive-Bayes and perceptron models of the
package train on these rule-filtered labels, so any score on this corpus is
in-sample. Figurative and idiomatic uses of the same reading (same
pronunciation) are kept.

The `source` and `status` columns of the reading table name the source of each
pronunciation and its strength (see `docs/dataset.md`).

For 30 words (apoio, rodo, bolo, cerca, tropeço, este, aposto, boto, esgoto, esposo,
interesse, modelo, namoro, nego, controlo, reembolso, concerto, endereço, segredo,
confesso, demos, pesa, pesas, olha, olhas, solta, soltas, logo, meta and percebe), `claude-haiku-5-5` wrote
the sentences and `claude-sonnet-5-5` labelled them blind. A sentence is in the corpus only when the
judge names the intended sense. The rule engine did not filter them, so the rules
disagree with the label on some of them (`docs/data_quality.md`).

## Words

The 162 words and their 362 readings are in
[`bifonia/data/heterophonic_homographs.csv`](https://github.com/TigreGotico/bifonia/blob/dev/bifonia/data/heterophonic_homographs.csv),
and [`docs/word_references.md`](https://github.com/TigreGotico/bifonia/blob/dev/docs/word_references.md)
describes each one.

## UPOS tags (`upos` configuration)

The `upos` configuration holds the rows of the default configuration that have tags, with three more fields:

| Field | Content |
|---|---|
| `tokens` | The surface tokens of `sentence`, split by `tugatagger.span.tokenize` |
| `upos` | One Universal Dependencies part-of-speech tag for each token. A token of several syntactic words has their tags joined by `+`: `do` is `ADP+DET`, `tornou-se` is `VERB+PRON` |
| `flag` | `true` when the tagger reported that the sentence does not use `word` with the part of speech of `pos` |

| File | Rows of the default configuration | Rows with tags | Tokens | Rows with `flag` |
|---|---:|---:|---:|---:|
| `upos/train.jsonl` | 155,498 | 124,392 | 1,262,020 | 99 |
| `upos/test.jsonl` | 38,700 | 30,954 | 314,025 | 22 |

The 38,771 sentences of the 30 words named above have no tags, and 81 other sentences have none, so these sentences are not in the `upos` files. Each row is on the same side of the split as in the default configuration.

A language model wrote the tags: Claude Opus 5.5 (`claude-opus-5-5`), 25 sentences in each request, with a tagging guide that follows the UD Portuguese treebanks. Each sentence went to the model with its `word`, `sense` and `pos` as a note. No person checked the tags. A sentence for which the model gave no valid line (a changed token or an unknown tag) is not in the configuration.

The same model and guide, with no note, tagged 400 test sentences of the UD Portuguese treebanks (100 of each). The tag is the gold tag for 95.26 % of the 8,374 surface tokens: Porttinari 98.32 %, Bosque 94.81 %, PUD 94.25 %, GSD 94.12 %. The treebanks do not agree with each other on some conventions (copula and auxiliary verbs, `que`, a preposition before an infinitive, the words of a name), and most of the differences are of these kinds.

In this dataset, the tag of `word` is the part of speech of `pos` for 150,570 of 150,686 rows (99.92 %) where `word` is a token of the sentence, with `AUX` counted as `VERB`. 

```python
from datasets import load_dataset

rows = load_dataset("TigreGotico/bifonia-pt-homographs", "upos", split="test")
list(zip(rows[0]["tokens"], rows[0]["upos"]))
```

## Citation

```bibtex
@misc{bifonia2025,
  title  = {bifonia: Portuguese Heterophonic Homograph Disambiguation},
  author = {JarbasAI / TigreGotico},
  year   = {2025},
  url    = {https://github.com/TigreGotico/bifonia},
  license = {Apache-2.0},
}
```
