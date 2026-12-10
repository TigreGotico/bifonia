# Tagger models

<!-- agent-hint
covers: how bifonia scores with the POS hint of each tugatagger system, and how a hint is combined with the rules
source: `benchmarks/tagger_models.json`, `benchmarks/tagger_combination.json`, `scripts/benchmark_extra_tagger.py`, `scripts/benchmark_tagger_combination.py`, `scripts/tagger_models_table.py`, `docs/img/plot_tagger_models.py`
generated: yes
verify: python scripts/tagger_models_table.py && git diff --exit-code docs/tagger_models.md
see: `docs/usage.md`, `docs/benchmarks.md`
-->

`add_extra_diacritics(..., tagger=...)` gives the UPOS tag of each homograph to `guess_sense`. This page gives the accuracy of that hint for every tugatagger system: no tagger, the `rules` and `brill` engines, and each ONNX model of the Hugging Face repo `TigreGotico/tugatagger-models`.

`python scripts/benchmark_extra_tagger.py --systems <names> --positivo <tsv>` writes `benchmarks/tagger_models.json`, and `python scripts/tagger_models_table.py` writes the tables below from that file. `python docs/img/plot_tagger_models.py` draws the plot.

![Sense accuracy per tagger system](img/tagger_models.png)

## How the hint is combined with the rules

`guess_sense` takes the sense that the tag names when exactly one sense of the word has that POS. Otherwise the rules decide. The bare hint overrides the rules in two cases where the tag is often wrong for the sense:

- A word at the start of a clause. A verb in the first person has no subject there ("Gelo os pratos antes do verão."), and the models tag it as a noun. The rules read the clause start well.
- A contraction. TugaTagger gives the tag of the first syntactic word, so "pelo" and "para" get ADP when the sense is a noun or a verb.

`add_extra_diacritics` therefore keeps a tag only when it is NOUN, VERB or ADJ (PROPN reads as NOUN, AUX as VERB) and the word is not the first word of a clause. The columns "every tag" below pass each tag to `guess_sense`, and the columns "hint" use the rule above.

## Systems

<!-- tagger:tagger -->
| System | Size (MB) | Sentences/s | Tag acc. test | Tag acc. wild | Tag-only acc. test | Tag-only acc. wild |
|---|---|---|---|---|---|---|
| linearsvc-lex-v1-full-int16 | 9 | 603.1 | 63.74 | 97.75 | 66.09 | 98.73 |
| bertimbau-base-ud-bosque | 434 | 25.9 | 87.40 | 96.81 | 91.84 | 98.58 |
| bertimbau-base-ud | 434 | 26.3 | 89.03 | 97.47 | 93.56 | 98.57 |
| linearsvc-morph-v1-clean-int8 | 4 | 642.0 | 66.39 | 97.41 | 69.01 | 98.46 |
| bertimbau-base-ud-bosque-int8 | 180 | 71.7 | 87.79 | 96.81 | 92.19 | 98.51 |
| linearsvc-morph-v1-clean | 18 | 619.2 | 66.61 | 97.46 | 69.18 | 98.46 |
| bertimbau-base-ud-equal-int8 | 110 | 65.1 | 89.05 | 97.41 | 93.25 | 98.52 |
| bertimbau-base-ud-equal | 434 | 28.8 | 89.05 | 97.43 | 93.18 | 98.52 |
| bertimbau-base-ud-int8 | 110 | 76.9 | 88.71 | 97.43 | 93.23 | 98.47 |
| linearsvc-window-v1-full-int16 | 9 | 7959.6 | 68.59 | 97.31 | 72.27 | 98.34 |
| linearsvc-morph-v1-clean-2e16-int16 | 2 | 540.2 | 68.73 | 97.10 | 71.61 | 98.30 |
| bertimbau-base-pt-pt-int8 | 110 | 60.1 | 88.01 | 96.58 | 92.76 | 98.47 |
| bertimbau-base-bosque | 434 | 29.6 | 90.51 | 96.46 | 94.24 | 98.31 |
| bertimbau-base-pt-br | 868 | 29.7 | 83.41 | 96.81 | 86.82 | 98.30 |
| bertimbau-base-pt-pt | 868 | 29.4 | 87.95 | 96.46 | 92.48 | 98.40 |
| bertimbau-base-bosque-int8 | 180 | 64.3 | 90.10 | 96.38 | 94.22 | 98.25 |
| bertimbau-base-pt-br-int8 | 110 | 58.7 | 84.00 | 96.90 | 87.91 | 98.24 |
| bertimbau-base-full-int8 | 110 | 68.7 | 85.84 | 96.95 | 90.11 | 98.21 |
| bilstm-morph-v1-clean | 146 | 247.1 | 75.74 | 96.55 | 78.74 | 98.15 |
| bertimbau-base-full | 868 | 30.2 | 86.66 | 96.95 | 90.69 | 98.23 |
| nupyml-perceptron-morph-v1-clean | 18 | 648.4 | 75.06 | 96.72 | 78.57 | 98.01 |
| bilstm-morph-v1-clean-int8 | 37 | 447.0 | 75.84 | 96.48 | 79.08 | 98.06 |
| nupyml-perceptron-morph-v1-clean-int8 | 4 | 646.3 | 74.73 | 96.69 | 78.18 | 97.98 |
| linearsvc-window-v1-clean-2e16-int16 | 2 | 7501.6 | 68.90 | 96.46 | 72.53 | 97.83 |
| nupyml-hmm-morph-v1-clean | 36 | 646.6 | 60.72 | 96.20 | 65.56 | 97.97 |
| nupyml-hmm-morph-v1-clean-int8 | 9 | 670.0 | 60.61 | 96.17 | 65.50 | 97.93 |
| bilstm-morph-v1-ud | 146 | 214.7 | 80.16 | 95.60 | 83.52 | 97.48 |
| bilstm-morph-v1-ud-wd-int8 | 37 | 380.6 | 84.68 | 95.78 | 87.95 | 97.31 |
| bilstm-morph-v1-ud-wd | 146 | 220.8 | 84.90 | 95.73 | 88.14 | 97.29 |
| bilstm-morph-v1-ud-int8 | 37 | 424.5 | 79.92 | 95.54 | 83.43 | 97.42 |
| nupyml-memm-morph-v1-clean | 18 | 579.3 | 80.66 | 94.33 | 85.80 | 96.95 |
| rules | - | 473.0 | 51.09 | 93.87 | 53.66 | 97.05 |
| nupyml-memm-morph-v1-clean-int8 | 4 | 594.0 | 80.44 | 94.25 | 85.75 | 96.86 |
| brill | - | 7020.8 | 49.42 | 92.90 | 52.49 | 97.11 |
| none | 0 | - | - | - | - | - |
| nupyml-hashed-linear-morph-v1-clean | 18 | 753.5 | 72.56 | 93.89 | 77.29 | 96.63 |
| nupyml-hashed-linear-morph-v1-clean-int8 | 4 | 616.8 | 72.30 | 93.82 | 76.96 | 96.52 |
<!-- /tagger:tagger -->

The tag accuracy counts the records whose word has senses of more than one POS. The tag-only accuracy counts the records where the tag names exactly one sense, and scores that sense. Speed is the number of sentences per second on one CPU thread (`TUGATAGGER_ONNX_THREADS=1`).

## Sense accuracy with every tag

<!-- tagger:raw -->
| System | test | sentences | wild | Positivo |
|---|---|---|---|---|
| linearsvc-lex-v1-full-int16 | 69.37 | 74.70 | 95.08 | 85.23 |
| bertimbau-base-ud-bosque | 91.42\* | 90.52 | 95.03 | 93.75 |
| bertimbau-base-ud | 92.96\* | 91.33 | 95.02 | 93.75 |
| linearsvc-morph-v1-clean-int8 | 71.78 | 73.49 | 94.85 | 82.39 |
| bertimbau-base-ud-bosque-int8 | 91.64 | 90.62 | 94.97 | 93.75 |
| linearsvc-morph-v1-clean | 71.90 | 73.39 | 94.85 | 81.82 |
| bertimbau-base-ud-equal-int8 | 92.55 | 91.33 | 94.95 | 93.75 |
| bertimbau-base-ud-equal | 92.58\* | 91.68 | 94.97 | 93.75 |
| bertimbau-base-ud-int8 | 92.55 | 91.03 | 94.95 | 93.75 |
| linearsvc-window-v1-full-int16 | 74.95 | 74.60 | 94.76 | 87.50 |
| linearsvc-morph-v1-clean-2e16-int16 | 74.07 | 74.95 | 94.68 | 84.66 |
| bertimbau-base-pt-pt-int8 | 92.17 | 89.82 | 94.86 | 92.61 |
| bertimbau-base-bosque | 93.50\* | 92.54 | 94.79 | 93.75 |
| bertimbau-base-pt-br | 86.98\* | 87.20 | 94.77 | 92.61 |
| bertimbau-base-pt-pt | 92.04\* | 89.52 | 94.80 | 93.75 |
| bertimbau-base-bosque-int8 | 93.38 | 92.49 | 94.74 | 93.75 |
| bertimbau-base-pt-br-int8 | 87.87 | 87.70 | 94.73 | 92.05 |
| bertimbau-base-full-int8 | 89.85 | 87.30 | 94.73 | 93.75 |
| bilstm-morph-v1-clean | 80.26\* | 77.27 | 94.62 | 92.05 |
| bertimbau-base-full | 90.44\* | 87.95 | 94.73 | 93.75 |
| nupyml-perceptron-morph-v1-clean | 80.09 | 77.57 | 94.50 | 91.48 |
| bilstm-morph-v1-clean-int8 | 80.51 | 77.57 | 94.56 | 92.05 |
| nupyml-perceptron-morph-v1-clean-int8 | 79.75 | 77.47 | 94.47 | 91.48 |
| linearsvc-window-v1-clean-2e16-int16 | 75.11 | 75.05 | 94.22 | 84.09 |
| nupyml-hmm-morph-v1-clean | 70.12 | 71.57 | 94.34 | 81.25 |
| nupyml-hmm-morph-v1-clean-int8 | 70.09 | 71.52 | 94.31 | 81.25 |
| bilstm-morph-v1-ud | 84.10\* | 81.10 | 93.99 | 92.61 |
| bilstm-morph-v1-ud-wd-int8 | 87.84 | 82.36 | 93.83 | 92.61 |
| bilstm-morph-v1-ud-wd | 88.12\* | 82.31 | 93.81 | 92.61 |
| bilstm-morph-v1-ud-int8 | 83.97 | 81.20 | 93.95 | 92.61 |
| nupyml-memm-morph-v1-clean | 86.26 | 81.15 | 93.39 | 92.05 |
| rules | 59.87 | 65.93 | 93.69 | 73.30 |
| nupyml-memm-morph-v1-clean-int8 | 86.24 | 81.35 | 93.30 | 92.05 |
| brill | 59.45 | 66.53 | 93.58 | 63.64 |
| none | 97.74 | 98.94 | 92.92 | 95.45 |
| nupyml-hashed-linear-morph-v1-clean | 79.14 | 77.72 | 93.22 | 91.48 |
| nupyml-hashed-linear-morph-v1-clean-int8 | 78.86 | 77.47 | 93.12 | 91.48 |
<!-- /tagger:raw -->

## Sense accuracy with the hint

<!-- tagger:filtered -->
| System | test | sentences | wild | Positivo |
|---|---|---|---|---|
| linearsvc-lex-v1-full-int16 | 93.50 | 96.32 | 94.35 | 87.50 |
| bertimbau-base-ud-bosque | 98.02\* | 98.99 | 94.28 | 94.89 |
| bertimbau-base-ud | 98.12\* | 99.04 | 94.26 | 94.89 |
| linearsvc-morph-v1-clean-int8 | 93.94 | 96.17 | 94.25 | 84.66 |
| bertimbau-base-ud-bosque-int8 | 97.99 | 98.94 | 94.23 | 94.89 |
| linearsvc-morph-v1-clean | 93.87 | 96.17 | 94.23 | 84.09 |
| bertimbau-base-ud-equal-int8 | 98.03 | 99.04 | 94.22 | 94.89 |
| bertimbau-base-ud-equal | 98.12\* | 99.04 | 94.22 | 94.89 |
| bertimbau-base-ud-int8 | 97.99 | 99.04 | 94.20 | 94.89 |
| linearsvc-window-v1-full-int16 | 95.39 | 96.82 | 94.17 | 89.77 |
| linearsvc-morph-v1-clean-2e16-int16 | 94.24 | 96.57 | 94.17 | 86.93 |
| bertimbau-base-pt-pt-int8 | 97.98 | 98.99 | 94.13 | 94.89 |
| bertimbau-base-bosque | 98.04\* | 99.04 | 94.08 | 94.89 |
| bertimbau-base-pt-br | 97.50\* | 98.84 | 94.08 | 94.32 |
| bertimbau-base-pt-pt | 98.18\* | 99.04 | 94.07 | 94.89 |
| bertimbau-base-bosque-int8 | 97.94 | 99.09 | 94.04 | 94.89 |
| bertimbau-base-pt-br-int8 | 97.44 | 98.84 | 94.04 | 93.75 |
| bertimbau-base-full-int8 | 97.72 | 98.99 | 94.02 | 94.89 |
| bilstm-morph-v1-clean | 96.82\* | 97.73 | 94.02 | 93.75 |
| bertimbau-base-full | 97.96\* | 99.04 | 94.02 | 94.89 |
| nupyml-perceptron-morph-v1-clean | 96.38 | 97.93 | 94.01 | 93.75 |
| bilstm-morph-v1-clean-int8 | 96.62 | 97.83 | 93.96 | 93.75 |
| nupyml-perceptron-morph-v1-clean-int8 | 96.46 | 97.98 | 93.93 | 93.75 |
| linearsvc-window-v1-clean-2e16-int16 | 94.82 | 96.62 | 93.72 | 86.36 |
| nupyml-hmm-morph-v1-clean | 91.98 | 96.42 | 93.72 | 83.52 |
| nupyml-hmm-morph-v1-clean-int8 | 91.99 | 96.37 | 93.70 | 83.52 |
| bilstm-morph-v1-ud | 97.10\* | 97.78 | 93.31 | 94.32 |
| bilstm-morph-v1-ud-wd-int8 | 97.05 | 97.73 | 93.30 | 94.32 |
| bilstm-morph-v1-ud-wd | 97.26\* | 97.78 | 93.28 | 94.32 |
| bilstm-morph-v1-ud-int8 | 97.00 | 97.78 | 93.27 | 94.32 |
| nupyml-memm-morph-v1-clean | 96.99 | 98.44 | 93.13 | 94.32 |
| rules | 88.03 | 93.09 | 93.06 | 74.43 |
| nupyml-memm-morph-v1-clean-int8 | 96.99 | 98.44 | 93.04 | 94.32 |
| brill | 86.41 | 93.20 | 92.95 | 65.91 |
| none | 97.74 | 98.94 | 92.92 | 95.45 |
| nupyml-hashed-linear-morph-v1-clean | 96.45 | 98.03 | 92.79 | 93.75 |
| nupyml-hashed-linear-morph-v1-clean-int8 | 96.48 | 98.03 | 92.68 | 93.75 |
<!-- /tagger:filtered -->

A star after a number marks a set that is a random sample of 5,000 records of `hf/test.jsonl` (seed 0). The Positivo set holds 176 real pt-BR sentences with the gold vowel of the target word, scored through `tugaphone`.

---
[← Word references](word_references.md) · [Index](index.md)
