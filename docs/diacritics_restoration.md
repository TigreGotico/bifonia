# Diacritics restoration as a homograph disambiguation task

<!-- agent-hint
covers: the homograph task framed as diacritics restoration
source: `bifonia/__init__.py:add_extra_diacritics`, `bifonia/scoring.py`, `tests/test_diacritized_input.py`, `tests/test_para_clause_initial.py`
generated: no
verify: python -m pytest -q tests/test_diacritized_input.py tests/test_para_clause_initial.py
see: `docs/dataset.md`, `docs/word_references.md`
-->

## The problem

Portuguese has heterophonic homographs: words whose spelling is identical but whose pronunciation depends on their **meaning** (`sense`). A rule-based G2P engine that does not disambiguate the sense will systematically mispronounce them.

The classic example:

| Written | Sense | IPA |
|---------|-------|-----|
| para | purpose (*goes to*) | `ˈpɐɾɐ` |
| para | stop (*halts*) | `ˈpaɾɐ` |

Two senses can also share a part of speech. `sede` *thirst* (`ˈsedɨ`) and *seat/HQ* (`ˈsɛdɨ`) are both nouns, distinguished only by vowel quality, so the disambiguation key is the meaning, not POS. A G2P that sees `para` or `sede` cannot know which IPA to emit.

## Framing as diacritics restoration

### Diacritics are standard Portuguese phonology

The acute and circumflex accents used here are standard Portuguese orthographic markers for vowel quality and are part of the language:

- **Acute (´)** marks an open vowel: *ó* = /ɔ/, *é* = /ɛ/
- **Circumflex (^)** marks a closed vowel: *ô* = /o/, *ê* = /e/

These accents appear in thousands of unambiguous words (*ótimo*, *ônibus*, *êxito*, *pé*, *pó*, and others), so a Portuguese G2P that reads accents already handles them. Insert the diacritised form before G2P, and such a G2P produces the correct vowel with no change to the downstream system.

AO1990 (the 1990 Orthographic Agreement) writes a small set of formerly-heterophonic words without these accents, the words this package covers. Under AO1990, *pára* (stops) is written *para*, orthographically identical to the preposition. Placing the diacritic on the verbal reading supplies the phonological signal the plain spelling lacks.

### Mapping to a sequence-labelling problem

The task: for each ambiguous token, decide whether to insert a diacritic and which one. All other tokens pass through unchanged.

| Canonical | Restored | Sense | Vowel |
|-----------|----------|-------|-------|
| para | para (unchanged) | purpose (ADP) | ɐ |
| para | **pára** | stop (VERB) | open a |
| pelo | **pêlo** | hair (NOUN) | closed e (fur) |
| pelo | pelo (unchanged) | by_the (ADP) | — |

| Canonical (continued) | Restored | Sense | Vowel |
|-----------|----------|-------|-------|
| sede | **sêde** | thirst (NOUN) | closed e |
| sede | **sêde** | be (VERB) | closed e |
| sede | **séde** | seat (NOUN) | open ɛ |
| sobre | **sôbre** | sail (NOUN) | closed o (nautical sail) |
| sobre | **sóbre** | leftover (VERB) | open ɔ (to be left over) |

```
Input:  O autocarro para em frente ao hospital.
Output: O autocarro pára em frente ao hospital.
         ↓ standard Portuguese G2P / TTS
IPA:    u ɐwtukɐˈʁu ˈpaɾɐ ẽj ˈfɾẽtɨ ɐu uʃpiˈtaɫ
```

Because the output uses only standard orthographic conventions, no TTS model retraining or phoneme-table modification is required.

### Diacritic convention

| Diacritic | Vowel quality | Typical reading |
|-----------|--------------|-----------------|
| acute (ó/é) | open /ɔ/ or /ɛ/ | verb / minority noun sense |
| circumflex (ô/ê) | closed /o/ or /e/ | dominant noun sense |

The polarity tracks **vowel quality**, not POS: where a word's senses share a POS (`sede`, both nouns) or invert the usual mapping (`colher`, `tola`), the diacritic still encodes the correct open/closed vowel. The full `(word, sense) → diacritized` table is in `bifonia/__init__.py`.

### Marks that need no context

A word with one reading can also lose its vowel signal under AO1990. Pre-AO *assembléia*, *heróico* and *seqüela* told a G2P the vowel. *assembleia*, *heroico* and *sequela* do not. After it marks the homographs, `add_extra_diacritics` restores such a mark from a second table, `bifonia/data/context_free_marks.csv`. These words have one reading of the bare form in the lect, so the restoration is a lookup per lect code:

| Canonical | pt-PT | pt-BR | Evidence for the vowel |
|-----------|-------|-------|------------------------|
| pera | **pêra** | pera | Infopédia [ˈperɐ]. In pt-BR, orthography2ipa already says [e] |
| voo | **vôo** | voo | Infopédia [ˈvou]. In pt-BR, orthography2ipa already says [o] |
| assembleia | assembleia | **assembléia** | Infopédia [ɐsẽˈblɐjɐ], Michaelis [asẽˈblɛjɐ] |
| heroico | heroico | **heróico** | In pt-PT, orthography2ipa already says [ɔ]. Michaelis [eˈɾɔjku] |
| sequela | **seqüela** | **seqüela** | Infopédia [sɨˈkwɛlɐ], Michaelis [seˈkwɛlɐ]. orthography2ipa reads the bare form without the glide. Not for most pt-BR sub-lects |

A row enters the table for a lect code only when it passes three checks. A cited norm wrote the mark. Every reading of the bare form in the lect's sources says the vowel of the mark. orthography2ipa gives that vowel for the marked form and another vowel for the unmarked form, in that code. [Marks that need no context](context_free_marks.md) gives the sources and the classes that stay out.

## Engines and accuracy

`bifonia` resolves the sense with **two interchangeable engines**, both pure Python (see `docs/methodology.md`):

- a **rule engine** (`scoring.py`, `noun_rules.py`, `verb_rules.py`, `senses.py`): a hand-crafted context scorer that inspects a ±4-word window using integer signals for determiners, pronouns, passive auxiliaries, copular verbs, infinitive markers, degree adverbs, and governing verbs, then narrows the winning POS to a `sense`. It needs no corpus.
- **learned per-word models** (`model.py`, trained by `scripts/train.py`): a Naive-Bayes log-odds classifier and an averaged perceptron, fit from the labelled corpus over the language-agnostic features in `features.py`.

`guess_sense` is a per-word ensemble. A word goes to the model only when the model passes the route gate in [`methodology.md`](methodology.md), and the rule engine serves every other word.

[`benchmarks.md`](benchmarks.md) gives the accuracy of each approach on the synthetic split (`scripts/benchmark_tagger.py`) and on the wild set of real Wikipedia and web sentences (`scripts/benchmark_ood.py`, `TigreGotico/bifonia-pt-homographs-wild`). The rules were developed on the wild set, so it measures regression, not generalisation. Its sentences are real, but agents labelled them: synthetic train and test sentences share phrasing, so synthetic accuracy runs higher, and neither score is held out. The POS taggers plateau because they cannot separate two senses that share a POS (for example `sede`): they get the dominant noun sense right and miss the minority one by construction.

### When the scorer succeeds

The scorer inspects a **±4-word window**. Representative signals:

- DET or QUANT immediately before → NOUN (+5)
- PRON immediately before → VERB (+5)
- Subjunctive conjunction (caso/embora/conquanto) before → VERB (+4)
- Negation/frequency adverb (não/nunca/sempre) before → VERB (+4)
- Passive auxiliary (foi/foram/fosse) before `posto` → NOUN (+8), the past participle of *pôr* is closed-o
- Governing verb before `sobre` (falou, discutiu, and others) → ADP (+6)
- `-mente` adverb directly after → VERB (+3); directly before → ADJ (+4)
- Copular verb before (é, está, ficou) → ADJ (+5)
- `DET NOUN ADJ` attributive pattern (DET at −2) → ADJ (+4), guarded at clause boundaries
- Control verb (aprendeu, começou, and others) in prev2–prev4 before `a colher` → VERB (+6)
- `para` that opens a clause (first word, or after `.,;:!?`), with no punctuation on it and a next word that is neither an `AFTER_PREP` word nor in `para_initial_verb_next.voc` → ADP (+4). The words `de`, `com`, `aí`, `aqui`, `ali`, `agora`, `imediatamente`, `tudo`, `enquanto`, `e`, `ou`, `mas`, `senão`, `por`, `quieto`, `quieta`, `quietos` and `quietas` keep the verb *parar*. Any other word reads the preposition (`Para mais informações`, `Para já`, `Para sempre`, `Para quando`, `Para 821 mil`). Known limits: `Para já com isso!`, `Para isso!`, `Para lá com isso!` and `Para logo que puderes.` read the preposition, and `Para aqui chegar, demorei.` and `Para com ele, fui sincero.` read the verb.

### Where it struggles

Common failure modes:

1. **No context**: sentence-initial or between-clause position where no signal fires.
2. **Locally indistinguishable pairs**: ADP `AFTER_PREP` (+5) beats VERB prev2-DET (+3), so "pára a medicação" and "para a casa" are the same locally. Telling them apart needs semantic comprehension: is the agent animate, or is the noun a destination?
3. **Long-range dependency**: the governing verb is three or more tokens away, for example "A nebulosa forma novas estrelas", where the subject is 3 tokens back.
4. **Shared-POS minority sense**: where two senses share a POS (`sede` thirst vs seat, `forma` mould vs shape, `molho` sauce vs bundle), the minority reading rides on a small set of meaning cues and is the largest single error source. See the per-bucket table in `methodology.md`.

### The `forma` / `molho` mould-vs-shape problem

`forma` carries two senses on two IPA forms: *mould* (`ˈfoɾmɐ`, closed-o, `NOUN`) and *shape* (`ˈfɔɾmɐ`, open-o, `VERB`), where *shape* absorbs manner/way/geometric-form readings and 3sg *formar*. The closed-o mould reading fires only on explicit baking-tin cues; everything else defaults to open-o. `molho` is parallel: *sauce* (`ˈmoʎu`, `NOUN`) vs *bundle* (`ˈmɔʎu`, `VERB`). Separating "baking mould" from "manner/way", or "sauce" from "bundle of keys", requires comprehension of the noun phrase that local context cannot always supply.

The learned models were trained to address these cases. On the real-text wild set they trail the rule engine ([`benchmarks.md`](benchmarks.md)), so the shipped model routes no word away from the rules.

## Learned statistical models

`scripts/train.py` fits per-word classifiers from the corpus using the language-agnostic features in `features.py` (positional skipgrams, a bag-of-window overlap, structural `.voc` membership, and morphology/position cues) and serialises them to `bifonia/data/sense_model_{nb,perceptron}.json`:

- **Naive-Bayes**: per-sense log-odds of each feature. It is interpretable, and the weights *are* the learned lexicons.
- **Averaged perceptron**: warm-started from the NB weights, discounting correlated cues NB double-counts. This is the model the ensemble ships.

Inference is a sparse dot product in pure stdlib (no numpy/sklearn), so the learned engine needs no package beyond the rules' own install. The rule engine is the corpus-free baseline and the fallback for any word the model is not routed to.

The rule scorer is a manual decision tree with soft (additive) edges: it degrades gracefully when signals conflict, and each of its signals corresponds to a learnable feature (DET before, PRON before, CONJ_SUBJ before) that the learned models pick up automatically from the corpus.

## Corpus

The labeled corpus is `bifonia/data/corpus.jsonl`, loaded by `bifonia/corpus.py` and exported by `scripts/dataset.py`:

```
python scripts/dataset.py --out data/
```

### Statistics

| Metric | Value |
|--------|-------|
| Total sentences | 193,481 |
| Train / test split | 154,924 / 38,557 |
| Unique ambiguous words | 159 |
| POS attributes | NOUN, VERB, ADP, ADJ, ADV, and the pairs NOUN\|VERB and ADJ\|NOUN |
| Domain coverage | science, medicine, engineering, biology, animals, objects, day-to-day, chit-chat, news, books/literature |

Sense-prediction accuracy for every approach is in [`benchmarks.md`](benchmarks.md).

### Record schema (`corpus.jsonl`)

| Field | Description |
|--------|-------------|
| `word` | Base (canonical) ambiguous word |
| `sense` | Meaning slug — the label to predict |
| `pos` | Descriptive UDEP POS attribute of that sense |
| `ipa` | IPA transcription this `(word, sense)` reading carries |
| `sentence` | Source sentence using the plain (undiacritized) word form |

The IPA table `bifonia/data/heterophonic_homographs.csv` carries the same fields minus `sentence` (columns `word,sense,pos,ipa,source,status`), one row per `(word, sense)`.

## Heavier model architectures

The learned engine is a lightweight per-word linear model. Larger neural models can push past it, particularly on the long-range and shared-POS cases, at the cost of a heavier runtime. The corpus and `{word, sense, ipa}` labels support all of them.

### BiLSTM (sequence labeller)

```
Input:  token sequence (lowercased, subword BPE or character CNN)
Output: per-token label ∈ {UNCHANGED, ACUTE, CIRCUMFLEX}
        (only applied at positions of known ambiguous words)
Loss:   cross-entropy, ignore non-ambiguous positions
```

### BERTimbau fine-tune

BERTimbau (neuralmind/bert-base-portuguese-cased) provides rich contextual embeddings. Fine-tune with a token classification head on the corpus records. The model has seen the ambiguous words in diverse contexts. No score for it is recorded in this repository.

Input: the `sentence` field.
Label: the position of the ambiguous word is tagged with its `sense` class.

### Sequence-to-sequence (diacritisation)

Cast the full task as character-level seq2seq:

```
Input:  "O autocarro para em frente ao hospital."
Target: "O autocarro pára em frente ao hospital."
```

A small encoder-decoder (T5-small or NLLB variant) fine-tuned on the corpus learns to insert diacritics end-to-end without an explicit sense intermediate step.

## Evaluation

Run the test suite as a sanity check:

```bash
python -m pytest tests/test_disambiguate.py -v
```

The `hf/train.jsonl` / `hf/test.jsonl` split is shuffled and stratified per `(word, sense)` with a fixed seed, so train and test are independently and identically distributed. A sentence that the committed split holds keeps its side when the corpus grows, so a model trained on an earlier train set never sees a test sentence of a later release. Use it directly, or build stratified k-folds over the corpus records by `(word, sense)` for cross-validation.

Key metrics: sense accuracy, precision/recall per `sense`, and the per-bucket breakdown that isolates the minority shared-POS senses (`sede`, `forma`, `molho`), the hardest cases.

## Hugging Face datasets

The `sense` label and per-reading `ipa` make this a heterophonic-homograph disambiguation benchmark, published as two datasets (schema `{word, sense, pos, ipa, sentence}`):

- [`TigreGotico/bifonia-pt-homographs`](https://huggingface.co/datasets/TigreGotico/bifonia-pt-homographs): the synthetic corpus with stratified train/test splits, for training and synthetic evaluation.
- [`TigreGotico/bifonia-pt-homographs-wild`](https://huggingface.co/datasets/TigreGotico/bifonia-pt-homographs-wild): real Wikipedia and web sentences labelled by language-model agents, a regression set for the rules, licensed CC-BY-SA-4.0.

```python
from datasets import load_dataset
synthetic = load_dataset("TigreGotico/bifonia-pt-homographs")
wild = load_dataset("TigreGotico/bifonia-pt-homographs-wild")
```

Together they fill a gap: no other PT-PT benchmark targets heterophonic-homograph pronunciation disambiguation at the sense level, and the wild set supplies a regression check on real sentences that the synthetic splits cannot.

---
[← Dataset](dataset.md) · [Index](index.md) · [Marks that need no context →](context_free_marks.md)
