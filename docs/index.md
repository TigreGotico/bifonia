# bifonia documentation

<!-- agent-hint
covers: the reading order of every documentation page
source: `docs/`
generated: no
verify: diff <(ls docs/*.md | sed 's|^docs/||' | grep -v '^index.md$' | sort) <(grep -oP '\]\(\K[^)#]+\.md(?=\))' docs/index.md | grep -v -e '^http' -e '^\.\./' | sort)
see: `README.md`, `AGENTS.md`
-->

bifonia picks the reading of a European-Portuguese heterophonic homograph from its sentence. The [README](../README.md) shows the install and a first call. These pages hold the detail.

Read the pages in this order:

1. [Usage](usage.md): the full API and the scoring signals.
2. [Methodology](methodology.md): how the corpus is built and how the two engines decide.
3. [Benchmarks](benchmarks.md): every accuracy number, and which ones a command reproduces.
4. [Data quality](data_quality.md): how the corpus labels are checked.
5. [Dataset](dataset.md): the corpus schema, counts and splits.
6. [Diacritics restoration](diacritics_restoration.md): the task framed as diacritics restoration.
7. [Marks that need no context](context_free_marks.md): the marks that a lookup restores, and the checks a row passes.
8. [Lects](lects.md): Brazilian, Uruguayan, African and Asian Portuguese.
9. [Word references](word_references.md): the IPA, senses and diacritized forms of each word.
10. [Generated verb-form lists](verb_lists.md): the word lists that a script writes from lemma lists.

The runnable scripts are in [examples/](../examples/).

## Language support

<!-- results:support -->
| lect | level | gold set | rules accuracy |
|---|---|---|---|
| pt-PT | full: senses, IPA and diacritics for every roster word; 271 of the 356 reading rows cite Infopédia, 28 cite Wiktionary (en), 15 cite the unified pronunciation lexicon, 13 cite Cunha & Cintra, and the other 29 cite only Priberam (21) or a native-speaker ruling (8) | [`bifonia-pt-homographs-gold`](https://huggingface.co/datasets/TigreGotico/bifonia-pt-homographs-gold) (2,233 sentences) and [`bifonia-pt-homographs-wild`](https://huggingface.co/datasets/TigreGotico/bifonia-pt-homographs-wild) (6,640 sentences) | 96.1% (gold), 93.0% (wild) |
| pt-BR | diacritics only: the pt-PT senses with the sourced rows of `bifonia/data/lect_overrides.csv` and `bifonia/data/context_free_marks.csv` | no sentence gold set; `tests/test_lect_overrides.py` and `tests/test_context_free_marks.py` check the rows | no sentence gold |
| es-CO | not supported: `add_extra_diacritics` raises `ValueError` | none | none |
| fr-FR | not supported: `add_extra_diacritics` raises `ValueError` | none | none |
| it-IT | not supported: `add_extra_diacritics` raises `ValueError` | none | none |
| de-DE | not supported: `add_extra_diacritics` raises `ValueError` | none | none |
| nl-NL | not supported: `add_extra_diacritics` raises `ValueError` | none | none |
| da-DK | not supported: `add_extra_diacritics` raises `ValueError` | none | none |
| kab | not supported: `add_extra_diacritics` raises `ValueError` | none | none |
| hi-IN | not supported: `add_extra_diacritics` raises `ValueError` | none | none |
| bn-IN | not supported: `add_extra_diacritics` raises `ValueError` | none | none |
| mwr | not supported: `add_extra_diacritics` raises `ValueError` | none | none |
| pt-UY | diacritics only, with the pt-BR rows of `bifonia/data/lect_overrides.csv` (inferred, not sourced) and no context-free marks | no sentence gold set, and `tests/test_lect_overrides.py` checks the rows | no sentence gold |
| pt-AO, pt-MZ, pt-CV, pt-GW, pt-ST, pt-TL, pt-MO | fallback to pt-PT: the pt-PT marks, with no override rows and no context-free marks | no sentence gold set | no sentence gold |

*Both scores are in-sample: LLM-labelled, rules tuned on these sets.*
<!-- /results:support -->

[orthography2ipa](https://github.com/TigreGotico/orthography2ipa) covers the languages that the table marks as not supported.

## Related projects

- [`TigreGotico/tugaphone`](https://github.com/TigreGotico/tugaphone): a Portuguese G2P for several Lusophone lects. It depends on bifonia and runs `add_extra_diacritics` before it phonemizes.
- [`TigreGotico/orthography2ipa`](https://github.com/TigreGotico/orthography2ipa): the grapheme-to-phoneme engine that tugaphone runs. Each context-free mark passed a check against it.
- [`TigreGotico/o2i-lexicons`](https://github.com/TigreGotico/o2i-lexicons): the `pt-PT` and `pt-BR` residual lexicons of orthography2ipa. Its NILC entries are a pt-BR source for the context-free marks.
- [`TigreGotico/tugalex`](https://github.com/TigreGotico/tugalex): a Portuguese pronunciation lexicon. Its AO1990 maps are the norm source of the context-free marks.
- [`TigreGotico/silabificador`](https://github.com/TigreGotico/silabificador): a rule-based Portuguese syllabifier.
