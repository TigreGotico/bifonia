# Generated verb-form lists

<!-- agent-hint
covers: which word lists of bifonia come from lemma lists, how a list is generated and how to add a verb
source: `scripts/gen_verb_lists.py`, `bifonia/locale/pt-pt/lemmas/`
generated: no
verify: python scripts/gen_verb_lists.py --check && python -m pytest -q tests/test_verb_lists_generated.py
see: `docs/usage.md`, `docs/methodology.md`
-->

A verb-form list of `bifonia/locale/pt-pt/` is a `.voc` file that holds forms of verbs, for example `copula.voc` or `trans_verbs.voc`. A script writes each of these files from a spec, the `.lemmas` file of the same name in `bifonia/locale/pt-pt/lemmas/`. The spec names the verbs. The [tugamorph](https://github.com/TigreGotico/tugamorph) conjugator gives their forms. A hand-typed list has gaps: one verb has its preterite and no imperfect, another has no plural.

The package keeps no runtime dependency on tugamorph. Only the script and its test import it, and the `test` extra installs it. The packaged `.voc` files hold the result. The `.lemmas` files are not package data.

## Commands

```bash
python scripts/gen_verb_lists.py          # write every generated list
python scripts/gen_verb_lists.py --check  # exit 1 when a committed list differs
python scripts/gen_verb_lists.py --refresh  # rewrite lemmas/nominal.txt
python -m pytest -q tests/test_verb_lists_generated.py
```

The script prints, for each list, the number of terms and the forms that it refused.

## The spec

```text
# default: finite,gerund
ficar
pôr	pret_perf 3sg,pret_perf 3pl

# extra
andar	# noun: floor; the hand list had it
```

- Each line before `# extra` is a lemma, with an optional filter after a tab. Without a filter the line takes the `# default:` filter of the file.
- Each line after `# extra` is a term that the list keeps by hand. A comment gives the reason.
- The `.voc` header, all lines before the first term, stays as it is. The terms are the sorted union of the generated forms and the extras.

### Filters

A filter is a comma list. Each item keeps cells of the conjugation, and an item that starts with `-` removes cells.

| Item | Cells |
| :--- | :--- |
| `finite` | Every tense and the infinitive. No participle and no gerund. |
| `gerund`, `infinitive`, any tense name | The cells of that tense. |
| `participle msg` | One cell of the participle. |
| `pres_ind 1sg` | One cell: tense, person and number. |
| `* 1sg` | That person and number in every tense. |
| `-pres_ind 1sg` | Removes the cell from the result. |

The rule that reads a list decides its filter. A rule that wants a verb before the word takes every finite form. A list of first person forms takes one cell. A list gets a participle or a gerund only when its rule reads one.

## Refused forms

The script does not add a generated form that is also one of these:

- a word of the roster (`heterophonic_homographs.csv`), for example `para`, `fora`, `sede`, `torno`;
- a word of `function_words.voc`, `articles.voc`, `ambiguous_preps.voc` or `determiners.voc`;
- a form in `lemmas/nominal.txt`: a form that reads as a noun, an adjective or a closed-class word;
- a form in `lemmas/refused.txt`: a noun or adjective form that the evidence of `nominal.txt` misses.

`python scripts/gen_verb_lists.py --refresh` writes `nominal.txt` for every form that the specs select. A form goes in when one of these holds:

- the form, its singular or its masculine is in a noun table of tugamorph (`noun_gender.json`, `noun_gender_ud.json`);
- the form has a non-verb reading in the UD function-word table of tugamorph;
- the form, its singular or its masculine follows a determiner (`o`, `um`, `do`, `na`, `esse`, `meu` and others) at least three times in `bifonia/data/corpus.jsonl`, and in at least 15% of its uses.

The singular and masculine rule catches the plural and the feminine of a noun (`baterias`, `metais`, `andares`). The corpus rule refuses some true verb forms (`deixava`, `dão`). The loss is a hole that stays open. A noun that no evidence reaches goes in `refused.txt`.

One limit is a choice of bifonia. The forms `coça` and `perca` stay in `head_verbs`, because their verb reading is what the rule for `tola` reads (`coça a tola`, `não perca a tola`) and it is the common one next to `tola`. The nouns `coça` (a beating) and `perca` (a fish) before `tola` read as the head too, because the rule does not check that a cue verb follows no article. Strict `xfail` tests in `tests/test_verb_lists_generated.py` name three such sentences.

A refused form that the list already had goes in the `# extra` section. The script prints, for each list, the number of terms and the number of refused forms by source.

## Lists

| List | Lemmas | Filter |
| :--- | :--- | :--- |
| `aux_verbs` | `ficar`, `ir`, `vir`, `voltar`, `seguir`, `sair`, `chegar`, `correr`, `passar` | Finite forms without the first person singular of the present. `chegar` keeps three cells. |
| `bundle_verbs` | Verbs of picking, buying and tying | Finite forms and the gerund, without the first person singular of the present. |
| `colher_aspect_verbs` | `ficar`, `andar`, `estar`, `continuar`, `voltar`, `pôr` | Finite forms and the gerund. `pôr` keeps the third person of the preterite. |
| `colher_control_verbs` | `começar` and ten control verbs | `começar` takes finite forms and the gerund. The others take the infinitive and the third person of the preterite. |
| `colher_list_governors` | Motion, help and aspect verbs | Finite forms and the gerund, without the first person singular of the present. |
| `copula` | `ser`, `estar`, `ficar`, `parecer` and others | Finite forms and the gerund, without the first person singular of the present. `ser` adds the participle. |
| `de_governing_verbs` | `gostar`, `desgostar`, `despegar`, `desapegar`, `trocar`, `olhar`, `pesar`, `soltar` | The first person singular of the present. The last three add the second and third person. |
| `forma_light_verbs` | `dar`, `ganhar`, `tomar`, `perder` | Finite forms, the gerund and the masculine singular participle. |
| `head_verbs` | Verbs that act on a head | Finite forms. |
| `passive_aux` | `ser` | The preterite, the pluperfect, the imperfect subjunctive and the future subjunctive. |
| `pelo_stranding_verbs` | `ir`, `passar`, `votar`, `optar`, `lutar`, `torcer` | Finite forms, the gerund and the masculine singular participle. |
| `possession_verbs` | `ter`, `possuir` | The third person and the infinitive. |
| `sede_have_verbs` | `ter`, `sentir`, `passar` | Finite forms. |
| `sede_motion_verbs` | `ir`, `voltar`, `mudar`, `seguir`, `regressar` | Finite forms without the first person singular of the present. |
| `sede_speaker_state` | `estar`, `ficar`, `andar` | The first and second person, in every tense. |
| `soak_verbs` | `deixar`, `pôr`, `meter`, `estar`, `ficar`, `andar` | Finite forms and the gerund, without the first person singular of the present. `deixar` adds the participle. |
| `trans_verbs` | Transitive verbs | The third person singular of the present, the imperfect and the preterite. `ter` takes finite forms. `poder`, `dever`, `querer`, `parecer` and `ficar` take the third person singular of the present. |

Other lists mix verb forms with nouns, adverbs or pronouns, for example `fora_verb_prev.voc` and `first_person_nouns.voc`. They stay by hand.

## Add a verb

1. Add the lemma to the `.lemmas` file of the list, with a filter when the default does not fit.
2. Run `python scripts/gen_verb_lists.py`.
3. Run `python scripts/gen_verb_lists.py --refresh`, then the script again. Read the refused counts. Add a noun or an adjective form that stays in a list to `lemmas/refused.txt`.
4. Run the benchmark on the corpus before and after (`python scripts/benchmark_tagger.py --no-taggers`). A form that turns a correct row into a wrong one needs a narrower filter for its lemma.

A verb that tugamorph has no paradigm for (`doer`) raises `NoParadigm`. Put its forms in the `# extra` section.
