# bifonia — usage guide

<!-- agent-hint
covers: the full API with its scoring signals, and the commands to install and test
source: `bifonia/__init__.py`, `bifonia/scoring.py`, `bifonia/noun_rules.py`, `bifonia/verb_rules.py`
generated: no
verify: sed -n '/^\x60\x60\x60python/,/^\x60\x60\x60/p' docs/usage.md | grep -vP '^\x60{3}' | python -I - && python -m pytest -q tests/test_disambiguate.py
see: `docs/methodology.md`, `README.md`
-->

bifonia picks the reading of a Portuguese heterophonic homograph from its sentence. These are words spelled the same way whose pronunciation depends on meaning, not only on part of speech. `sede` means *thirst* (`ˈsedɨ`, closed e) or *headquarters* (`ˈsɛdɨ`, open e). `forma` means *mould* (`ˈfoɾmɐ`) or *shape* (`ˈfɔɾmɐ`). `molho` means *sauce* (`ˈmoʎu`) or *bundle* (`ˈmɔʎu`). A text-to-speech front end that guesses wrong says the wrong word out loud. bifonia picks the right reading, and therefore the right IPA, from context.

## Install

```bash
uv pip install --prerelease=allow bifonia    # latest alpha from PyPI
uv pip install --prerelease=allow -e ".[test]"   # from a clone, with pytest
```

bifonia has no runtime dependencies. The optional extra `tagger` installs TugaTagger (see [Part-of-speech hint](#take-the-hint-from-tugatagger)). bifonia publishes alpha releases from the `dev` branch, so `--prerelease=allow` gives the API that these pages describe.

## Quick start

```python
from bifonia import tokenize, is_ambiguous, guess_sense, disambiguate, add_extra_diacritics, proper_flags

words = tokenize("A sede de conhecimento move-nos.")
i = words.index("sede")
guess_sense(words, i)     # "thirst"
disambiguate(words, i)    # "ˈsedɨ"
```

```python
words = tokenize("Vou para casa depois do trabalho.")
for i, word in enumerate(words):
    if is_ambiguous(word):
        print(word, "→", disambiguate(words, i))
# para → ˈpɐɾɐ  (purpose / ADP reading)
```

## API

### `tokenize(text) → list[str]`
Split text into lowercase word tokens. Trailing sentence punctuation (`. , ; : ! ?`) stays on the token it follows (`"toda."`), and the hyphen of an enclitic stays on the clitic (`"torno-me"` → `["torno", "-me"]`). The context scorer uses both as clause and verb signals. `is_ambiguous`, `guess_sense` and `disambiguate` accept these tokens directly, so search for a word with `is_ambiguous` or by its stripped form, not with `words.index(...)`, when the word can end a clause.

### `is_ambiguous(word) → bool`
True if the word is a known heterophonic homograph.

### `guess_sense(words, idx, pos=None, proper=False, postag=None) → str | None`
Returns None for a word that is not a homograph in the roster. Primary entry point. Returns the most likely **meaning slug** (the label to predict) for the word at position *idx* based on its context, for example `"thirst"`, `"seat"`, `"stop"`. A diacritized token (*séde*, *pára*) gives its sense directly. Otherwise this uses the **per-word ensemble**: the learned model serves words that it is routed to and clears its margin on, and the rule engine serves the rest. In the shipped model no word is routed to the model, so the rule engine answers for every word. Pass `pos=` to force the rule resolver within that POS. Pass `proper=True` for a mid-sentence capitalised token, which biases the NOUN reading and skips the model. A first word that has a preposition reading (*pelo*, *para*, *sobre*) takes the preposition when it carries this flag ("Pelo Pedro", "Para Maria"). The exception is a first word, then a comma, then one name that ends a clause. That word gets no NOUN bias, so an imperative with a vocative keeps the verb reading: `add_extra_diacritics("Para, Rui!")` returns "Pára, Rui!". A first *para* before *todos* or *todas* is the preposition: `add_extra_diacritics("Para todos os gostos.")` returns "Para todos os gostos.". In a question, a word between a first *que* and a finite verb is a noun: `add_extra_diacritics("Que jogo jogas?")` returns "Que jôgo jogas?". A first word and a comma that start a list of nouns to the end of the sentence give a noun: `add_extra_diacritics("Almoço, jantar e ceia.")` returns "Almôço, jantar e ceia.". `proper_flags(text)` gives this flag for each token. A word written all in capitals is not a name signal on its own. After a first word in title case, an all-caps token such as an acronym, a roman numeral or an initial still marks that first word as a name. Pass `postag=` to supply an external POS tag (for example from spaCy or Stanza). The tag decides only when that POS maps to exactly one sense of the word. Otherwise the ensemble decides.

### `sense_is_sure(words, idx, proper=False) → bool`
Returns `True` when a diacritic, a rule, a cue or the model chose the sense that `guess_sense` gives. Returns `False` when that sense is a fallback: the default reading, a tie, or a choice that only a word-frequency prior makes. It also returns `False` for a word that is not a homograph. It does not say whether the sense is correct: a rule can be sure and wrong. Two fallbacks still give `True`: the default reading of `este`, and a tie between cues for `bola`.

```python
from bifonia import sense_is_sure, tokenize
sense_is_sure(tokenize("Eu jogo à bola."), 1)   # True
sense_is_sure(tokenize("Jogo"), 0)              # False
```

### `guess_pos(words, idx, proper=False) → str | None`
Returns None for a word that is not a homograph in the roster. Otherwise returns the **lexical class that selects the word's pronunciation**: `"ADP"`, `"ADV"`, `"NOUN"`, `"VERB"`, or `"ADJ"`. For a plain token it returns the rule scorer's winning class (`bifonia.scoring.guess_pos`), with no learned model. For a diacritized token it maps the sense from `guess_sense` back to its lexical class.

> **This is not a part-of-speech tagger and must not be used as one.** The tag is chosen to land on the correct IPA, and can deliberately disagree with the word's syntactic function. The clearest case is an **adjective used as a noun**: in *"aquela tola comprou um carro"*, `tola` is syntactically a NOUN (the subject), but keeps the *adjective* reading (`foolish`, closed ˈtolɐ), so `guess_pos` returns `"ADJ"`. The roster even tags that sense `ADJ|NOUN`, so an external NOUN tag defers to the rules rather than forcing the concrete `head` noun (open ˈtɔlɐ). For genuine POS tagging use a real tagger (spaCy, Stanza). For pronunciation use `guess_sense`/`disambiguate`.

### `disambiguate(words, idx, pos=None, sense=None, postag=None) → str`
Returns the IPA transcription for the word at *idx*, selected by **meaning**. Pass `sense=` to choose the reading directly (`disambiguate(words, i, sense="seat")`), `pos=` to fix the POS before the sense is resolved within it, or `postag=` to pass an external POS-tag hint through to the ensemble.

### `proper_flags(text) → list[bool]`
Returns one flag per token of `tokenize(text)`. A flag is `True` for a capitalised token inside the sentence, a likely proper noun. Pass the flag of a token as `proper=` to `guess_sense` or `guess_pos`.

```python
proper_flags("Ontem o Porto ganhou ao Benfica.")
# [False, False, True, False, False, True]
```

An external tag decides only where one part of speech maps to exactly one sense. The seat and thirst senses of `sede` are both nouns, so the rules decide here:

```python
from bifonia import tokenize, guess_sense

words = tokenize("A sede da empresa fica em Lisboa.")
print(guess_sense(words, words.index("sede"), postag="NOUN"))   # seat
```

This example runs the calls on one sentence and shows the `sense` override of `disambiguate`:

```python
from bifonia import tokenize, guess_sense, disambiguate, add_extra_diacritics

sentence = "Resolveu o problema desta forma simples."
words = tokenize(sentence)
i = words.index("forma")

print(guess_sense(words, i))                    # shape
print(disambiguate(words, i))                   # ˈfɔɾmɐ
print(disambiguate(words, i, sense="mould"))    # ˈfoɾmɐ
print(add_extra_diacritics(sentence))           # Resolveu o problema desta fórma simples.
```

`add_extra_diacritics` rewrites each homograph with a disambiguating diacritic (acute for the open vowel, circumflex for the closed vowel) that a downstream grapheme-to-phoneme stage can read directly.

### `AMBIGUOUS_WORDS` and `HOMOGRAPHS`
`AMBIGUOUS_WORDS` is the set of the 162 roster words that `is_ambiguous` tests. `HOMOGRAPHS` maps each word to its `{sense: ipa}` readings. See [Word coverage](#word-coverage).

### `add_extra_diacritics(sentence, lang="pt-PT", *, context_free=True, tagger=None) → str`
Returns the sentence with non-canonical diacritics inserted on ambiguous words, to force correct downstream G2P output. *lang* selects the lect, and `None` means the default. bifonia reads Portuguese only. It reads a tag case-insensitively, with `_` read as `-`: `pt`, `pt_PT` and `PT-pt` give `pt-PT`, and `pt_br` gives `pt-BR`. A tag without a region gives `pt-PT`. A tag of another language, such as `en` or `es-ES`, raises `ValueError`. `pt-BR`, `pt-UY` and their sub-lects apply the rows in `bifonia/data/lect_overrides.csv`; every other Portuguese tag keeps the European marks. See [Lects](lects.md).

After the homographs, the function writes the marks that need no context from `bifonia/data/context_free_marks.csv`, such as *pêra* for pt-PT and *assembléia* for pt-BR. Each row names the pt-PT and pt-BR lect codes where it passed, and a tag takes the rows of its longest matching code. `None` and a bare `pt` mean `pt-PT`. See [Marks that need no context](context_free_marks.md). The table follows the readings of orthography2ipa. A caller with another G2P can pass `context_free=False`, and the function then writes the homograph marks only:

```python
add_extra_diacritics("O dia subsequente.", lang="pt-BR")                       # 'O dia subseqüente.'
add_extra_diacritics("O dia subsequente.", lang="pt-BR", context_free=False)  # 'O dia subsequente.'
```

| Diacritic | IPA | Vowel quality |
|-----------|-----|---------------|
| `ó` / `é` | /ɔ/ / /ɛ/ | open vowel |
| `ô` / `ê` | /o/ / /e/ | closed vowel |

The African and Asian lects pt-AO, pt-MZ, pt-CV, pt-GW, pt-ST, pt-TL and pt-MO have no rows and keep the European marks. See [Lects](lects.md).

### `marked_forms() → frozenset[tuple[str, str]]`

`marked_forms()` returns the `(bare word, marked form)` pairs of the homograph diacritic table, such as `("sede", "séde")` and `("sede", "sêde")`. Senses that share a mark yield one pair, so a word can appear more than once but never with the same marked form. Only homograph marks are included, not the context-free marks that `add_extra_diacritics` also writes. A caller that writes its own marks, such as a text-to-speech front end, can read the table from here instead of keeping a private copy:

```python
from bifonia import marked_forms

("sede", "séde") in marked_forms()  # True
```

## Part-of-speech hint

bifonia works without a tagger. The `postag` hint is optional and helps only some homographs.

### Pass the hint by hand

The rules read each sentence below wrongly. A hint of `VERB` gives the right reading:

```python
from bifonia import tokenize, guess_sense
for sentence, word in [("À noite jogo xadrez.", "jogo"),
                       ("Quando acordo, tomo café.", "acordo"),
                       ("À noite gosto de ler.", "gosto")]:
    words = [w.strip(".,") for w in tokenize(sentence)]
    i = words.index(word)
    print(word, guess_sense(words, i), guess_sense(words, i, postag="VERB"))
# jogo game play
# acordo agreement wake
# gosto taste like
```

Each line shows the word, the sense without a hint, and the sense with `postag="VERB"`.

In these sentences a verb follows a time phrase or a conjunction, and the rules read it as a noun. The hint decides, because each of the three words has one verb sense.

A wrong tag gives a wrong sense. With `postag="NOUN"`, the same three calls return `game`, `agreement` and `taste`.

The hint does not help a word whose senses share one part of speech. The seat and thirst senses of `sede` are both nouns, so the rules decide between them for every noun tag.

### Take the hint from TugaTagger

`add_extra_diacritics` can ask a tagger where its rules are unsure. Install the extra:

```bash
uv pip install --prerelease=allow "bifonia[tagger]"
```

The extra installs `tugatagger`. It is never a required dependency. The `tagger` argument of `add_extra_diacritics` controls the hint:

| `tagger` | Effect |
|---|---|
| `None` or `False` (default) | No tagging. The output is the same with and without the extra. |
| `True` | The `rules` engine of TugaTagger. Without the extra this means no tagging, and no warning appears. |
| an object | Its `tag(sentence)` method must return `(token, UPOS)` pairs, as `TugaTagger(engine=...).tag` does. |

The tag can replace a correct answer of the rules. `sense_is_sure` is `False` also when a rule leads to the default reading, and the function accepts a tag of another part of speech. With a tagger that tags every word as VERB, "O segredo é simples." gives "segrédo". The function tags a sentence only when `sense_is_sure` is `False` for one of its homographs, and it tags that sentence once. The tag then decides only if it names exactly one sense of the word. A word takes the tag of the tagger token that covers exactly its characters, so a word that the tagger splits or merges gets no hint.

```python
from bifonia import add_extra_diacritics
sentence = "No chuveiro choro e a água leva as lágrimas."
print(add_extra_diacritics(sentence))               # No chuveiro chôro e a água leva as lágrimas.
print(add_extra_diacritics(sentence, tagger=True))  # No chuveiro chóro e a água leva as lágrimas.
```

### Measured effect

`scripts/benchmark_extra_tagger.py` scores each record three ways: the rules alone, the tag as `postag` for every record ("override"), and the tag only where the rules are unsure, as `add_extra_diacritics` does it. The result is in `benchmarks/extra_tagger.json`, with TugaTagger 3.19.1a1. A record is right when its sense equals the gold sense. "Asked" counts the records that used a tag. "Fixed" and "broken" compare a record with the rules alone.

| Set | Reading | Right | Wrong | Accuracy | Asked | Fixed | Broken |
|---|---|---|---|---|---|---|---|
| `hf/test.jsonl`, 38,700 | rules alone | 36,226 | 2,474 | 93.61% | | | |
| | override, `rules` | 25,513 | 13,187 | 65.93% | 38,700 | 362 | 11,075 |
| | unsure only, `rules` | 36,270 | 2,430 | 93.72% | 5,252 | 204 | 160 |
| | override, `onnx` | 36,183 | 2,517 | 93.50% | 38,700 | 1,820 | 1,863 |
| | unsure only, `onnx` | 37,694 | 1,006 | 97.40% | 5,252 | 1,479 | 11 |
| `tests/test_sentences.jsonl`, 1,984 | rules alone | 1,963 | 21 | 98.94% | | | |
| | override, `rules` | 1,375 | 609 | 69.30% | 1,984 | 0 | 588 |
| | unsure only, `rules` | 1,963 | 21 | 98.94% | 94 | 0 | 0 |
| | override, `onnx` | 1,812 | 172 | 91.33% | 1,984 | 6 | 157 |
| | unsure only, `onnx` | 1,966 | 18 | 99.09% | 94 | 3 | 0 |
| wild set, 6,640 | rules alone | 6,175 | 465 | 93.00% | | | |
| | override, `rules` | 6,232 | 408 | 93.86% | 6,640 | 172 | 115 |
| | unsure only, `rules` | 6,173 | 467 | 92.97% | 744 | 1 | 3 |
| | override, `onnx` | 6,305 | 335 | 94.95% | 6,640 | 196 | 66 |
| | unsure only, `onnx` | 6,176 | 464 | 93.01% | 744 | 3 | 2 |

`tagger=True` has no measured gain on real sentences. On the wild set it loses 2 records, on `tests/test_sentences.jsonl` it changes nothing, and on `hf/test.jsonl` it gains 44 records. These numbers are from an environment that also had `tugamorph`, which the `tagger` extra does not install. With the extra alone, the `rules` engine fixes 111 records and breaks 162 on `hf/test.jsonl` (93.48%), a loss of 51 records against the rules alone. For this reason the hint is off by default.

The `onnx` engine gains 3.79 points on `hf/test.jsonl`. Of its 1,479 fixed records, 1,395 are on the words whose corpus sentences a language model wrote and judged ([Methodology](methodology.md)). On the other words it fixes 84 records and breaks 1. On the two other sets it changes 5 records or fewer. To use it, pass `TugaTagger(engine="onnx", model=..., revision=...)` as `tagger`. It needs `tugatagger[onnx,bert]`, which the `tagger` extra does not install.

The override helps on the wild set because it also replaces rules that are sure and wrong. The same override loses on the two other sets. The wild set is in-sample for the rules and LLM-labelled.

## Word coverage

The roster has 162 words and 363 `(word, sense)` readings. The IPA for each reading is in `bifonia/data/heterophonic_homographs.csv`, keyed on `(word, sense)`, and `HOMOGRAPHS` holds the same table in Python:

```python
from bifonia import HOMOGRAPHS
len(HOMOGRAPHS)                          # 176
sum(map(len, HOMOGRAPHS.values()))       # 400
HOMOGRAPHS["sede"]                       # {'seat': 'ˈsɛdɨ', 'thirst': 'ˈsedɨ', 'be': 'ˈsedɨ', 'legal_context': 'ˈsɛdɨ'}
```

The disambiguation axis is **vowel quality** (open ɔ/ɛ against closed o/e). The hard core is the same-POS pairs that a tagger cannot separate: `sede`, `corte`, `forma`, `molho`, `bola`, `cor`, `lobo`, `polo` and `tola`.

[`word_references.md`](word_references.md) lists every word with its senses, IPA and diacritized forms.

## Scoring heuristic

The disambiguator assigns an integer score to each applicable POS using signals derived from the ±4-word context. The POS with the highest score wins. A tie, or a best score of zero or below, falls back to `DEFAULT_POS[word]`. The winning POS is then **narrowed to a sense**: for most words each POS maps to exactly one sense, so the lookup is direct. `sede`, `molho` and `tola` have hand-written resolvers. `sede` reads sense-specific cues (`bifonia/locale/pt-pt/sede_{seat,thirst}_cues.voc`), for example `sede de X` → thirst, `sede da empresa` → seat. `bola`, `cor`, `forma`, `lobo` and `polo` use the generic cue resolver over the `SENSE_CUES` registry in `bifonia/cues.py`.

**ADP signals (score_adp)**
- Governing verb before (`falou sobre`, `discutir sobre`, and others) → +6
- `AFTER_PREP` pronoun/noun after (`para mim`, `sobre ele`) → +5
- `NEVER_AFTER_PREP` token immediately after → strongly negative

**NOUN signals (score_noun)**
- DET or QUANT immediately before → +5
- `do` / `da` genitive contraction after → +3
- Passive auxiliary before `posto` (`foi posto`) → +8, the past participle of *pôr* is closed-o

**VERB signals (score_verb)**
- PRON immediately before → +5 (+2 if sentence position 1)
- DET/QUANT directly after (direct object) → +3, with exclusions for contracted preps
- Negation/frequency adverb before (`não`, `nunca`, `sempre`) → +4
- `-mente` adverb directly after → +3
- Passive auxiliary before → +4
- Infinitive immediately before → −5 (nominal context), guarded against clause boundaries
- Temporal conjunction before (`quando`, `enquanto`) → +2
- Subjunctive conjunction before (`caso`, `embora`) → +4
- `fora` takes none of these signals. A cue of the pluperfect of *ser* or *ir* gives +8: a past participle after it (`fora decidido`), an enclitic pronoun on it (`fora-lhe dito`), or a pronoun, relative, `se` or negation right before it (`ela fora rica`). Without a cue, the adverb wins (`DEFAULT_POS`)

**ADJ signals (score_adj)**
- Copular verb before (`é`, `está`, `ficou`, and others) → +5
- Degree intensifier before (`muito`, `bastante`, `completamente`) → +2
- `-mente` adverb before → +4 (predicative: "particularmente seco")
- `DET NOUN ADJ` attributive pattern (DET at −2, content word at −1) → +4, suppressed across clause boundaries (comma/period on raw −1 token)
- Post-positive: bare content noun immediately before, no clause boundary, next is not a direct-object DET → +3

See `bifonia/scoring.py`, `bifonia/noun_rules.py` and `bifonia/verb_rules.py` for the complete signal table and per-word overrides.

## Punctuation handling

All context lookups strip trailing punctuation (`.,;:!?`) from neighbour tokens before set membership tests. This prevents false negatives when a word appears immediately before a comma or sentence boundary.

## Orthographic normalisation

The scorer operates on plain (AO1990) orthography. Diacritized input (`pára`, `pêlo`, `côrte`, and others) is handled directly: `guess_sense` reads the sense straight off the diacritic, for example *séde* → seat, *sêde* → thirst, *pára* → stop, without context scoring. One form can serve several senses: *chôco* is addled or cuttlefish. For such a form the diacritic narrows the choice, and the context scorer picks among the allowed senses. The `bifonia._DIACRITIZED_TO_BASE` and `_DIACRITIZED_TO_SENSES` maps back this lookup.

## Engines, training, and benchmarks

`guess_sense` draws on two interchangeable engines (see `docs/methodology.md`): the corpus-free rule engine and corpus-trained learned models (Naive-Bayes and an averaged perceptron). The model artefacts are `bifonia/data/sense_model_{nb,perceptron}.json`.

Retrain the learned models from the labelled corpus:

```bash
python scripts/train.py --model both          # rebuilds both JSON artefacts
python scripts/train.py --model perceptron --min-count 3 --seed 1337
```

Measure sense-prediction accuracy two ways:

```bash
python scripts/benchmark_tagger.py --no-taggers   # synthetic test split (per-word breakdown)
uv pip install --prerelease=allow huggingface_hub
python scripts/benchmark_ood.py                   # wild real-text set (downloads from Hugging Face)
```

`benchmark_tagger.py --no-taggers` runs to the end and exits 0 on the committed corpus. Both scripts also score spaCy and Stanza when those packages and their Portuguese models are installed. [`benchmarks.md`](benchmarks.md) gives the results.

---
[Index](index.md) · [Methodology →](methodology.md)
