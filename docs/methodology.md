# Methodology: dataset construction and disambiguation algorithm

<!-- agent-hint
covers: how the corpus is built and how the rule and learned engines decide
source: `scripts/train.py`, `scripts/dataset.py`, `bifonia/scoring.py`, `bifonia/noun_rules.py`, `bifonia/verb_rules.py`, `bifonia/senses.py`, `bifonia/model.py`
generated: no
verify: python -m pytest -q tests/test_scoring.py tests/test_model.py tests/test_hf_split.py
see: `docs/benchmarks.md`, `docs/dataset.md`
-->

## Overview

The `bifonia` package disambiguates 162 Portuguese heterophonic homographs: words spelled identically but pronounced differently depending on their **meaning** (`sense`). Disambiguation is served by **two interchangeable engines**, both pure Python with no heavy runtime dependency:

1. **A rule engine** (`bifonia/scoring.py`) that predicts the `sense` from the local ±4-word context using hand-written rules and `.voc` wordlists. It needs no corpus, so it is the zero-resource baseline.
2. **Learned per-word models** (`bifonia/model.py`, trained by `scripts/train.py`): a Naive-Bayes log-odds classifier and an averaged perceptron, fit from the labelled corpus over the features in `bifonia/features.py`.

`guess_sense` combines them as a **per-word ensemble**: a word goes to the model only when the model passes the route gate described below, and the rule engine serves every other word.

Both engines rest on a labelled corpus of 194,198 Portuguese sentences, one ambiguous word per sentence, labelled with a meaning slug (`sense`) and a descriptive `pos` attribute.

The bucket key is the **meaning**, not part of speech: two senses can share a POS. `sede` *thirst* (closed /ˈsedɨ/) and *seat/HQ* (open /ˈsɛdɨ/) are both nouns, separated only by vowel quality. `pos` is a descriptive attribute (the dominant grammatical reading of a sense) and may repeat across the senses of a word.

---

## Dataset construction

### Source of truth

The canonical corpus is `bifonia/data/corpus.jsonl`, one JSON record per line, `{"word", "sense", "pos", "ipa", "sentence"}`. The per-reading IPA table lives in `bifonia/data/heterophonic_homographs.csv` (columns `word,sense,pos,ipa,source,status`), keyed on `(word, sense)`. `bifonia/corpus.py` loads the JSONL into a `CORPUS` dict (`word → {sense: [sentences]}`) at import time.

### LLM-assisted generation, native review, scorer filtering

`scripts/corpus_gen.py` fans sentence generation out to multiple coding-agent providers in parallel (by default the `opencode-free`, `kilo` and `mimo` providers; `GEN_AGENTS` overrides the list). For each `(word, sense)`, a prompt specifies the target meaning and the hard patterns to cover, for example passive-voice frames for `posto` *station*, control-verb phrases for `colher` *harvest*, and route-noun context for `pelo` *by_the*. Generated sentences are run through the scorer: misclassifications either reveal a real scorer weakness (fix the rule) or a labelling error (fix the label or discard). Only sentences the scorer handles correctly are admitted, so the corpus carries no blind-generation label noise. Using several independently prompted agents widens vocabulary and phrasing variety.

**Statistics:**

| Metric | Value |
|---|---|
| Total sentences (`corpus.jsonl`) | 194,198 |
| Train / test split (`hf/`) | 155,498 / 38,700 |
| Words covered | 162 |

The sentences of 30 words (apoio, rodo, bolo, cerca, tropeço, este, aposto, boto, esgoto, esposo, interesse, modelo, namoro, nego, controlo, reembolso, concerto, endereço, segredo, confesso, demos, pesa, pesas, olha, olhas, solta, soltas, logo, meta, percebe) come from a different path. `claude-haiku-5-5` wrote them through the Message Batches API, in five registers and four cue styles. `claude-sonnet-5-5` then read each sentence with the list of senses of its word, in shuffled order and blind to the intended sense. A sentence is in the corpus only when the judge names the intended sense. The rule engine does not filter these sentences, because a corpus that the rules filter cannot measure the rules. `python scripts/corpus_gen.py --merge <file> --no-rules-filter` merges a staged file this way and prints how many sentences the rules read differently. The split is built from `corpus.jsonl`, so every split sentence is a corpus sentence. `python scripts/dataset.py --hf --out <dir>` prints the counts for a fresh split.

The sentences of *logo*, *meta* and *percebe* (120 per sense, 118 for the logotype and 119 for the verb form of *meta*) follow the same rules with two differences. Both models ran through the `claude` command line, not through the Message Batches API: `claude-haiku-5-5` wrote 24 sentences for each sense and register (five registers, four cue styles, six sentences per style), and `claude-sonnet-5-5` judged them blind in groups of 25, with the two senses of the word in shuffled order. One sentence with an agreement error was dropped. The rule engine disagrees with the label on 60 of the 118 logotype sentences, 36 of the 119 sentences of the verb form of *meta*, 72 of the 120 barnacle sentences and 1 of the 120 goal sentences. It agrees with all sentences of the adverb *logo* and the verb *percebe*. The writer made many sentences with a bare noun in a headline (*Marca de cerveja revela logo moderno*) or a verb form with a subject or a clause far from it. The rules read these as the default sense. They are limits of the rules, not label errors, and `docs/word_references.md` states them. The word lists of the cues were first built from these sentences and then cut back to the frames that the common sense cannot have, so the agreement on the cues that stay is in-sample.

---

## Disambiguation algorithm

`guess_sense` is a **per-word ensemble** over two engines. For each ambiguous token it consults the learned model where that word is routed to the model and clears its margin, and falls back to the rule engine otherwise. An explicit `pos` override always uses the rule resolver. `disambiguate` selects the IPA for the resolved `(word, sense)`. `guess_pos` gives the rule scorer's lexical class.

**`guess_pos` is not a syntactic POS tagger.** It reports the lexical class that *selects the pronunciation*, which can deliberately disagree with the word's function in the sentence. An adjective used as a noun is the clearest case: in *"aquela tola comprou…"* `tola` is the syntactic subject (NOUN) yet takes the adjective reading (`foolish`, closed ˈtolɐ), so `guess_pos` returns `"ADJ"` to reach the right IPA. The roster even tags that sense `ADJ|NOUN`, so an external NOUN tag defers to the rules instead of forcing the concrete `head` noun. The output is an internal signal for sense/IPA resolution only. Use a dedicated tagger for real POS.

### Rule engine

The scorer (`bifonia/scoring.py`, with `noun_rules.py` and `verb_rules.py`) is a context-based integer-scoring system. For each candidate POS, a function (`score_adp`, `score_noun`, `score_verb`, `score_adj`) produces an integer score from signals in the ±4-word window. The POS with the highest score wins, and ties break to `DEFAULT_POS[word]`.

The scorer then **narrows the winning POS to a `sense`** (`resolve_sense`). For most words each POS maps to exactly one sense, so this is a direct lookup. Where one POS carries several senses, `resolve_sense` calls the cue resolver for the words in `SENSE_CUES` (`bola`, `cor`, `forma`, `lobo`, `polo`) or a hand-written resolver (`sede`, `molho`, `tola`). For `sede`, whose two main senses (*thirst*, *seat/HQ*) are both nouns, `_resolve_sede` reads sense-specific cues from the local context: the preposition frame is the strongest signal (`sede de X` → thirst, `sede da/do X` → seat), reinforced by the `bifonia/locale/pt-pt/sede_{seat,thirst}_cues.voc` wordlists in the ±3 window. The rule engine needs no corpus, which makes it the right fit for a fork of a low-resource language.

A handful of readings are genuinely ambiguous on the local pattern alone and need a wider cue to resolve. `molho` is the clearest: `molho de chaves`/`lenha` is a bundle (open ɔ), `molho de tomate` a sauce (closed o), and an edible green can go either way. `colhi um molho de salsa` (a bunch) versus `o bife tinha molho de salsa` (a sauce) is decided by a gathering verb in the left window; `deixar/pôr de molho` is the soaking idiom, which is closed like the sauce, so the default needs no cue. `gosto de molho` is the sauce genitive. These hooks live in `bundle_things.voc`, `bundle_ambiguous.voc` and `bundle_verbs.voc`. `soak_verbs.voc` feeds only the learned models' `CUE:soak` feature. The remaining cases need full-sentence understanding, which a ±4-word window cannot give.

A word can occur twice in one sentence with two senses. The `sede` resolver reads a cue word for an occurrence only when no other occurrence of the word is nearer to that cue (`rivals` and `is_own` in `bifonia/text.py`). In *Cheguei na sede da empresa com muita sede*, *empresa* is a cue of the first *sede* only, so the second *sede* takes the default, thirst. For `forma`, a fixed construction decides before any cue. A bare *forma* after a form of *dar*, *ganhar*, *tomar* or *perder* is the shape (*dá forma*, `forma_light_verbs.voc`). *de forma* is the manner. The exception is *pão de forma*, where *forma* is the mould, unless *alguma*, *nenhuma*, *geral*, *que* or *tal* follows (*de forma alguma*). Every other *forma* reads the mould cues of the whole text, and a cue counts for each such occurrence (*Pré-aqueça o forno. Coloque a massa na forma.*). The imperatives *asse* and *unte* count in their own clause only. A token that ends in a full stop, a semicolon, an exclamation mark or a question mark closes a clause, so in *Asse o bolo; a forma dele ficou perfeita* the cue *asse* does not reach *forma*. The light-verb rule does not apply when a comma stands before *forma* or a mould cue follows it, directly or after *de* (*Ganhei forma de silicone*). Known limit: in *Corte o pão de forma uniforme* the manner reading is lost, because *pão de forma* reads as the loaf. In the corpus, 24 of 25 sentences with *pão de forma* have the loaf.

### Learned models

`bifonia/model.py` loads per-word classifiers trained by `scripts/train.py` from the labelled corpus:

- **Naive-Bayes**: per-sense log-odds of each feature (the bias is the log-prior). The weights are interpretable, and they *are* the learned lexicons.
- **Averaged perceptron**: warm-started from the NB weights and trained with lazy averaging, discounting correlated cues that NB double-counts. This is the model the ensemble ships.

Both serialise to one JSON shape (`bifonia/data/sense_model_nb.json` and `sense_model_perceptron.json`) and score by a single sparse dot product: `score[sense] = bias[word][sense] + Σ feats · weights[word][sense]`, argmax wins. Inference is plain dict arithmetic (`json` + `pathlib` + `bifonia/features.py`); no numpy, sklearn, or other runtime dependency.

The feature extractor (`bifonia/features.py`) is the **same** at training and inference, so the model cannot suffer train/serve skew. It carries no hardcoded Portuguese and no per-word logic. Language knowledge enters only through the `.voc` membership sets and the weights a model learns. Feature families:

| Family | Example | What it captures |
|---|---|---|
| Positional skipgrams | `L1=o`, `L4=…`, `R1=de`, `R3=…` | tokens at fixed offsets (`L1..L4`, `R1..R3`); `<BOS>`/`<EOS>` at edges |
| Bag-of-window overlap | `W=forno`, `W=empresa` | counts of tokens in the ±4 window (the "overlap" features) |
| Structural membership | `L1∈determiners`, `prev∈copula` | slot ∈ structural `.voc` set (determiners, pronouns, clitics, copula, …) |
| Morphology / position | `self_sfx=INF`, `R1_mente`, `R1_deverbal`, `pos0` | suffixes/affixes of the target and its neighbours, sentence position |

The structural `.voc` sets encode grammar (generic across Romance languages), not per-word lexical semantics. The model learns lexical cues from the `W=` and positional tokens. Porting to a related language means swapping the corpus and `.voc` files and retraining, since this file is language-agnostic.

### Per-word ensemble routing

`scripts/train.py` trains only on `hf/train.jsonl`, never on test. A seeded per-word validation fold drives perceptron early-stopping. The **`route` gate** uses the behavioural set in `tests/test_sentences.jsonl`, which language-model agents wrote. A word is flagged `route="model"` only when the word has at least three behavioural cases, the model gets more of them right than the rules, and the model loses no case that the rules get right. Otherwise it stays on the rules. The flag and a `margin_tau` threshold are written per word into the model JSON. At inference `guess_sense` reads them: model-routed words above their margin use the model, everything else uses the rules. In the shipped `sense_model_perceptron.json`, no word has `route="model"`. Training is deterministic, so the same seed yields byte-identical JSON.

### Rule signal types

| Signal class | Example | Reasoning |
|---|---|---|
| **DET/PRON before** | `o gosto`, `um sobre` | Determiner introduces a nominal phrase |
| **DET/article after** | `gosto o/a` | Direct-object NP signals finite VERB |
| **AFTER_PREP nouns/pronouns** | `para mim`, `sobre ele` | Standard arguments of prepositions |
| **Infinitive after (for `para`)** | `para correr` | Purpose clause = ADP |
| **PASSIVE_AUX before (for `posto`)** | `foi posto` | Past participle of pôr = NOUN IPA |

| Signal class (continued) | Example | Reasoning |
|---|---|---|
| **Control verb in prev2–prev4** | `aprendeu a colher` | Infinitive complement = VERB |
| **Deverbal noun suffix** | `para análise` | Nominalised purpose = ADP |
| **Degree adverb (-mente before)** | `particularmente seco` | Predicative ADJ |
| **Copula at prev2** | `está pronto para` | Predicative construction = ADP |
| **-mente adverb after** | `seco rapidamente` | Adverb modifies finite VERB |

| Signal class (more) | Example | Reasoning |
|---|---|---|
| **Governing verb set (SOBRE_GOV)** | `falou sobre` | Explicit ADP governing verb |
| **Frequency adverb before `sobre`** | `sempre sobre uma fatia` | "sobrar" finite VERB |
| **`pelo` + feminine article** | `pelo as batatas` | `pelar` VERB (por+o ≠ a/as) |
| **`pelo` + route noun** | `pelo interior` | Geographic ADP pattern |
| **Past participle after `fora`** | `fora decidido` | Pluperfect passive of ser = closed *fôra* |
| **Enclitic pronoun on `fora`** | `fora-lhe dito` | Only a verb hosts an enclitic = closed *fôra* |

### Punctuation stripping

Token neighbours are stripped of trailing punctuation (`.,;:!?`) before set lookups. This prevents false negatives when a word occurs before a comma or period in the source text, for example `"ti,"` failing to match the `AFTER_PREP` entry `"ti"`.

### Rule design principles

Rules are conservative: each fires on a clear linguistic pattern, not a statistical quirk of the corpus, and every signal is motivated by a grammatical argument, for example "contracted prepositions cannot introduce verbal direct objects".

---

## Architecture

The design is layered, so a cue behaves the same way in the rules and in the model features:

```
bifonia/__init__.py  public API: tokenize, guess_sense, disambiguate, add_extra_diacritics
bifonia/data.py      loads the roster CSVs and lect overrides (HOMOGRAPHS, POS_SENSES)
bifonia/text.py      strip / accent-fold / proximity-weighted cue scoring   (shared, stdlib)
bifonia/cues.py      SENSE_CUES + FEATURE_CUES: the cue registry             (single source of truth)
bifonia/context.py   shared wordlists and token-window tests
bifonia/scoring.py   guess_pos, with the ADP and ADJ context scores
bifonia/noun_rules.py, verb_rules.py   the NOUN and VERB context scores
bifonia/senses.py    resolve_sense: the sede/molho resolvers + one generic cue resolver
bifonia/features.py  language-agnostic features, incl. CUE:<sense> from the registry
bifonia/model.py     loads and scores the learned NB / perceptron JSON models
bifonia/corpus.py    loads bifonia/data/corpus.jsonl into CORPUS
bifonia/vocab.py     loads the .voc wordlists of a locale
bifonia/infopedia.py loads bifonia/data/infopedia_pt.csv, the Infopédia entries
bifonia/data/        roster CSVs, corpus.jsonl, lect_overrides.csv, context_free_marks.csv, model JSON
bifonia/locale/<lang>/*.voc   editable context + meaning wordlists
scripts/             training, dataset export and benchmark scripts
scripts/baselines.py a Baseline protocol + baselines, imported as a library (no command line)
```

The meaning cues that disambiguate same-spelling readings live in **one declarative registry** (`bifonia/cues.py`), read by both the rule resolver and the model feature extractor. To add a same-POS word to the cue resolver, add its `.voc` wordlists and one `SENSE_CUES` entry, with no new resolver code. Each word also needs its rows in `bifonia/data/heterophonic_homographs.csv`. Porting to a related language means supplying `.voc` files and, optionally, a corpus, since the algorithm carries no hardcoded Portuguese.

---

## Benchmark comparison

Sense-prediction accuracy is measured two ways. `scripts/benchmark_tagger.py` evaluates on the **synthetic** test split (the test partition of the generated corpus, with the same generator and labels as the training split). `scripts/benchmark_ood.py` evaluates on the **wild set** of real Wikipedia and web sentences (`TigreGotico/bifonia-pt-homographs-wild`, downloaded on demand). Language-model agents labelled the wild set, and the rules were developed on it, so the script measures regression, not generalisation. The sentences are real text, but agents labelled them and the score is in-sample. Each approach sees the plain (un-diacritised) form, and the POS taggers map their POS output back to a sense.

Synthetic splits overstate accuracy, because their train and test sentences share phrasing. The wild set uses real sentences with agent labels, so it is a closer regression check than the synthetic split. On it, the corpus-trained models trail the rules, because the corpus labels come from the rules.

Models trained on the corpus do not beat the rules on the wild set. The corpus is rule-labelled, so a model can at best mimic the rules in-distribution, and it scores lower on real text. This holds for Naive-Bayes, the averaged perceptron and the classic Yarowsky decision list alike. The rules remain the strongest predictor, and an external POS tag can fuse on top of them (see `postag` in [`usage.md`](usage.md)). The hybrid mode trusts an external tagger only where one part of speech maps to exactly one sense. Everywhere else the rules decide.

The POS taggers (spaCy, Stanza) hit a **structural ceiling**: POS cannot separate two senses that share a part of speech, so a tagger gets the majority sense right and the minority sense wrong by construction.

[`benchmarks.md`](benchmarks.md) gives the results and says which ones a command reproduces. Run the benchmarks yourself (both report per-word breakdowns):

```bash
python scripts/benchmark_tagger.py --no-taggers    # synthetic test split
python scripts/benchmark_tagger.py --word sede     # one word only
uv pip install --prerelease=allow huggingface_hub
python scripts/benchmark_ood.py                    # wild real-text set (downloads from Hugging Face)
```

`benchmark_tagger.py --no-taggers` runs to the end and exits 0 on the committed corpus.

---

## Why this approach is tractable for Portuguese

The rule engine works because Portuguese has a small set of heterophonic homographs that matter for TTS. This package covers 162 words. [`word_references.md`](word_references.md) gives the phonological conditions that make a spelling pair heterophonic, and the pairs that fail them.

For most words the disambiguation reduces to a few clear grammatical contrasts (NOUN vs VERB, ADP vs VERB) reliably signalled by the ±4-word context: determiners, pronouns, infinitive markers, passive auxiliaries, copular verbs. Where two senses share a POS (`sede`), a meaning resolver reads sense-specific cues from the same window. The scorer does **not** attempt to tag full sentences. It only resolves the meaning of one pre-identified ambiguous token, which is a much easier problem than full POS tagging.

The hand-crafted rule set does **not** generalize to other languages:

- Languages with large homograph inventories, for example English, where hundreds of words are heterophonic (*lead*, *wind*, *row*, *wound*, and others), would require a general tagger, not a hand-crafted rule set of this size.
- Languages with free word order make the ±4-word window less reliable as a signal.
- Languages with rich morphology often resolve ambiguity through agreement suffixes that appear on the target word itself, so no context scanning is needed at all.

Portuguese is a fortunate special case: few words need disambiguation, and they are disambiguated by strong, local grammatical cues.

The learned path carries no such Portuguese-specific assumptions. Its feature extractor is language-agnostic, so a fork for a related language supplies a corpus and `.voc` files and retrains, reusing the same algorithm.

---

## Orthographic normalisation (AO1990)

Some diacritized forms are unambiguous: *pára* (stop), *pêlo* (hair), *côrte* (court), and others. The acute/circumflex marks the vowel quality directly, so:

- `guess_sense` reads the meaning straight off a diacritized token, for example *séde* → seat, *sêde* → thirst, *pára* → stop, without invoking the context scorer. A form shared by several senses (*chôco*: addled or cuttlefish) only narrows the choice, and the context scorer picks among the allowed senses. The `_DIACRITIZED_TO_SENSES` and `_DIACRITIZED_TO_BASE` maps in `bifonia/__init__.py` back this lookup.
- Plain (AO1990) tokens are resolved by the context scorer. `add_extra_diacritics` performs the reverse: it inserts the non-canonical diacritic that forces the resolved reading in a downstream rule-based G2P.

---

## Limitations

- **European Portuguese first:** the IPA, wordlists, and orthographic conventions are those of **European Portuguese (EP)**. `add_extra_diacritics(..., lang="pt-BR")` applies the Brazilian differences in `bifonia/data/lect_overrides.csv`, and [Lects](lects.md) lists the words that differ. The IPA column stays European for every lect.
- **`pelo` hair vs by_the:** the body-hair NOUN reading is recognised by possession verbs (`ter`, `possuir`) governing `pelo` and by past-participle context for the passive-agent `by_the` ADP pattern, handled by suffix heuristics in the scorer.
- **Context window:** the scorer inspects only ±4 words. Long-range dependencies, for example a subject noun phrase 5+ words before the verb, are outside its reach and are an irreducible error source for a local rule-based system.
- **Sentence-level ambiguity:** a small number of sentences are genuinely ambiguous without full semantic interpretation, for example `para sempre` = *stop* "stops always" vs *purpose* "forever". These are handled as known limitations rather than with fragile rules.
- **Dataset licence:** sentence content is original, and no copyrighted text is used. The sentences are Apache-2.0. The `ipa` values from Infopédia have the label [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), and Porto Editora gave no permission for them ([notice](../bifonia/data/LICENSE.infopedia)).

---
[← Usage](usage.md) · [Index](index.md) · [Benchmarks →](benchmarks.md)
