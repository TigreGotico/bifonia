# bifonia: word references

<!-- agent-hint
covers: the IPA, senses and cues of each of the 162 roster words
source: `bifonia/data/heterophonic_homographs.csv`, `bifonia/data/plural_forms.csv`, `bifonia/data/infopedia_pt.csv`
generated: no
verify: python scripts/gen_plural_forms.py --check && python -m pytest -q tests/test_infopedia.py tests/test_plural_forms.py
see: `docs/usage.md`, `README.md`
-->

Per-word reference for European-Portuguese (pt-PT) heterophonic homographs: words spelled identically across meanings but pronounced differently. The axis of disambiguation for most pairs is open vs. closed stressed vowel. Each entry links to the authoritative dictionary (Infopédia) and notes the disambiguation cue.

The disambiguation key is the **meaning** (`sense`), the `pos` column is the descriptive grammatical reading of that sense and may repeat (both senses of `sede` are nouns).

The page lists all 162 words in `bifonia/data/heterophonic_homographs.csv`. The [Index](#index) and the [Word entries](#word-entries) describe 28 words in full. The [Extended roster](#extended-roster) gives 97 more words in one table, and [Diacritic-collapse and noun/noun pairs](#diacritic-collapse-and-nounnoun-pairs) gives 7 more. [Wiktionary-sourced pairs](#wiktionary-sourced-pairs) gives 14 more, [Lexicon-sourced pairs](#lexicon-sourced-pairs) gives 13 more, and [Pairs of logo, meta and percebe](#pairs-of-logo-meta-and-percebe) gives the last 3. The IPA on this page is the Infopédia transcription, except for those 27 words.

## Diacritic convention

The diacritic convention encodes vowel quality (acute = open, circumflex = closed):

| Diacritic | Vowel | Example |
|-----------|-------|---------|
| acute (ó/é/á) | open vowel /ɔ/, /ɛ/, /a/ | pára (stop) |
| circumflex (ô/ê) | closed vowel /o/, /e/ | pêlo (hair) |
| no diacritic | default / ADP reading | para (to), pelo (by) |

---

## Index

| Word | Senses (pos) | IPA contrast | Infopédia |
|------|-------------|--------------|-----------|
| acerto | NOUN / VERB | E fechado /e/ vs E aberto /ɛ/ | [acerto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/acerto) |
| acordo | NOUN / VERB | O fechado /o/ vs O aberto /ɔ/ | [acordo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/acordo) |
| cerro | NOUN / VERB | E fechado /e/ vs E aberto /ɛ/ | [cerro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/cerro) |
| choro | NOUN / VERB | O fechado /o/ vs O aberto /ɔ/ | [choro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/choro) |
| colher | NOUN / VERB | E aberto /ɛ/ vs E fechado /e/ | [colher](https://www.infopedia.pt/dicionarios/lingua-portuguesa/colher) |
| começo | NOUN / VERB | E fechado /e/ vs E aberto /ɛ/ | [começo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/começo) |
| conserto | NOUN / VERB | E fechado /e/ vs E aberto /ɛ/ | [conserto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/conserto) |
| coro | NOUN / VERB | O fechado /o/ vs O aberto /ɔ/ | [coro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/coro) |
| corte | NOUN(court,fem) / VERB(cut+subj,masc) | O fechado /o/ (royal court) vs O aberto /ɔ/ (cut/subj) | [corte](https://www.infopedia.pt/dicionarios/lingua-portuguesa/corte) |
| fora | ADV / VERB | O aberto /ɔ/ (advérbio, preposição, interjeição) vs O fechado /o/ (mais-que-perfeito de ser e ir) | [fora](https://www.infopedia.pt/dicionarios/lingua-portuguesa/fora) |
| forma | NOUN(mould) / VERB(shape+verb) | O fechado /o/ (fôrma = molde) vs O aberto /ɔ/ (figura, modo, 3sg formar) | [forma](https://www.infopedia.pt/dicionarios/lingua-portuguesa/forma) |

| Word (continued) | Senses (pos) | IPA contrast | Infopédia |
|------|-------------|--------------|-----------|
| gosto | NOUN / VERB | O fechado /o/ vs O aberto /ɔ/ | [gosto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/gosto) |
| gozo | NOUN / VERB | O fechado /o/ vs O aberto /ɔ/ | [gozo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/gozo) |
| jogo | NOUN / VERB | O fechado /o/ vs O aberto /ɔ/ | [jogo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/jogo) |
| molho | NOUN(sauce, soaking) / VERB(bundle) | O fechado /o/ (sauce and soaking) vs O aberto /ɔ/ (bundle + 1sg molhar) | [molho](https://www.infopedia.pt/dicionarios/lingua-portuguesa/molho) |
| olho | NOUN / VERB | O fechado /o/ vs O aberto /ɔ/ | [olho](https://www.infopedia.pt/dicionarios/lingua-portuguesa/olho) |
| para | ADP / VERB | A átono /ɐ/ vs A tónico /a/ | [para](https://www.infopedia.pt/dicionarios/lingua-portuguesa/para) |
| pelo | ADP / NOUN / VERB | schwa /ɨ/ vs E fechado /e/ vs E aberto /ɛ/ | [pelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/pelo) |
| peso | NOUN / VERB | E fechado /e/ vs E aberto /ɛ/ | [peso](https://www.infopedia.pt/dicionarios/lingua-portuguesa/peso) |
| porto | NOUN / VERB | O fechado /o/ vs O aberto /ɔ/ | [porto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/porto) |
| posto | NOUN / VERB | O fechado /o/ vs O aberto /ɔ/ | [posto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/posto) |

| Word (more) | Senses (pos) | IPA contrast | Infopédia |
|------|-------------|--------------|-----------|
| rego | NOUN / VERB | E fechado /e/ vs E aberto /ɛ/ | [rego](https://www.infopedia.pt/dicionarios/lingua-portuguesa/rego) |
| seco | ADJ / VERB | E fechado /e/ vs E aberto /ɛ/ | [seco](https://www.infopedia.pt/dicionarios/lingua-portuguesa/seco) |
| sede | NOUN(HQ) / NOUN(thirst) | E aberto /ɛ/ (HQ) vs E fechado /e/ (thirst) | [sede](https://www.infopedia.pt/dicionarios/lingua-portuguesa/sede) |
| sobre | ADP / NOUN / VERB | O fechado /o/ (ADP + NOUN náutico) vs O aberto /ɔ/ (VERB conjuntivo) | [sobre](https://www.infopedia.pt/dicionarios/lingua-portuguesa/sobre) |
| tola | NOUN / ADJ | O aberto /ɔ/ vs O fechado /o/ | [tola](https://www.infopedia.pt/dicionarios/lingua-portuguesa/tola) |
| torre | NOUN / VERB | O fechado /o/ vs O aberto /ɔ/ | [torre](https://www.infopedia.pt/dicionarios/lingua-portuguesa/torre) |
| transtorno | NOUN / VERB | O fechado /o/ vs O aberto /ɔ/ | [transtorno](https://www.infopedia.pt/dicionarios/lingua-portuguesa/transtorno) |

---

## Word entries

### acerto

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| settlement (NOUN) | ɐˈseɾtu | acêrto | exatidão, ajuste, resultado certeiro, correct answer, hit, success | *Foi um acêrto de política económica.* / «acerto de contas» |
| adjust (VERB) | ɐˈsɛɾtu | acérto | 1.ª pessoa de *acertar* (conseguir, atingir o alvo), I get right / I hit | *Acérto sempre nas previsões do tempo.* |

For non-native speakers: the NOUN means something went right, a bull's-eye or a correct guess. The VERB means "I get it right / I hit the target".

[acerto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/acerto) · verb lemma *acertar*

### acordo

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| agreement (NOUN) | ɐˈkoɾdu | acôrdo | pacto, convenção, agreement, deal | *O acôrdo de paz foi assinado.* / «de comum acordo» |
| wake (VERB) | ɐˈkɔɾdu | acórdo | 1.ª pessoa de *acordar* (despertar ou concordar), I wake up | *Acórdo sempre cedo nos dias úteis.* |

For non-native speakers: "acordo" after a determiner (o acordo, um acordo) is nearly always NOUN. Sentence-initial, or after a pronoun (eu acordo), is VERB.

[acordo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/acordo) · verb lemma *acordar*

### cerro

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| hill (NOUN) | ˈseʁu | cêrro | outeiro, monte baixo, hill, knoll (literary/regional) | *O gado pastava no cêrro.* |
| shut (VERB) | ˈsɛʁu | cérro | 1.ª pessoa de *cerrar* (fechar, cravar), I close / I lock | *Cérro os olhos e adormeço.* |

For non-native speakers: "cêrro" is a hillock, used mainly in rural or literary Portuguese. In most dialects this distinction is very subtle.

[cerro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/cerro) · verb lemma *cerrar*

### choro

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| weeping (NOUN) | ˈʃoɾu | chôro | pranto, também género musical brasileiro | *O chôro da criança acordou todos.* |
| weep (VERB) | ˈʃɔɾu | chóro | 1.ª pessoa de *chorar*, I cry | *Chóro quando vejo filmes tristes.* |

For non-native speakers: Brazilian Portuguese speakers recognise *choro* primarily as the music genre.

[choro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/choro) · verb lemma *chorar*

### colher

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| spoon (NOUN) | kuˈʎɛɾ | colhér | utensílio de cozinha (E aberto na tónica), spoon | *A colhér de sopa ficou na gaveta.* |
| harvest (VERB) | kuˈʎeɾ | colhêr | infinitivo de *colher* (apanhar, recolher) (E fechado), to gather, harvest, pick | *Vou colhêr as maçãs amanhã.* |

For non-native speakers: the VERB is an infinitive. Most occurrences with a determiner before are NOUN.

[colher](https://www.infopedia.pt/dicionarios/lingua-portuguesa/colher) · verb lemma *colher*

### começo

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| beginning (NOUN) | kuˈmesu | comêço | início, princípio, beginning, start | *O comêço do projeto foi difícil.* |
| begin (VERB) | kuˈmɛsu | coméço | 1.ª pessoa de *começar*, I begin / I start | *Coméço sempre pelo mais difícil.* |

[começo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/começo) · verb lemma *começar*

### conserto

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| repair (NOUN) | kõˈseɾtu | consêrto | reparação, arranjo, repair, fix | *O consêrto do motor ficou caro.* |
| mend (VERB) | kõˈsɛɾtu | consérto | 1.ª pessoa de *consertar* (reparar), I repair / I fix | *Consérto bicicletas no meu tempo livre.* |

For non-native speakers: distinct from *concerto* (musical concert, spelled with *c*).

[conserto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/conserto) · verb lemma *consertar*

### coro

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| choir (NOUN) | ˈkoɾu | côro | conjunto de cantores, refrão, choir, chorus, leather (archaic) | *O côro da catedral ensaia às sextas.* |
| blush (VERB) | ˈkɔɾu | córo | 1.ª pessoa de *corar* (ruborizar-se), I roast/tan, I sing in chorus | *Córo ao sol da tarde.* |

[coro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/coro) · verb lemma *corar*

### corte

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| court (NOUN) | ˈkoɾtɨ | côrte | «a corte» (feminino): corte real, séquito de um monarca, royal court | *A côrte do rei reuniu-se no salão.* |
| cut (VERB) | ˈkɔɾtɨ | córte | «o corte» (masculino): incisão, golpe, corte de cabelo/orçamental/energia, também conjuntivo de *cortar* «que corte» | *Um córte no dedo sangrou bastante.* |

For non-native speakers: "côrte" (court) is grammatically feminine ("a côrte do rei"). "córte" (cut) is masculine ("um córte no dedo") and also the present subjunctive of *cortar*.

[corte](https://www.infopedia.pt/dicionarios/lingua-portuguesa/corte) · verb lemma *cortar*

### fora

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| outside (ADV) | ˈfɔɾɐ | fóra | advérbio «no lado exterior; noutro local que não a própria habitação; no estrangeiro; ao longo de», preposição «salvo, exceto», interjeição «Fora!», outside, out, abroad, except | *Está frio lá fóra.* / «fora de casa» |
| had_been (VERB) | ˈfoɾɐ | fôra | pretérito mais-que-perfeito do indicativo de *ser* e de *ir* (1.ª e 3.ª pessoas), had been, had gone | *A carta fôra escrita na véspera.* / «se eu fora rico» |

For non-native speakers: the pluperfect is a literary tense, and the adverb is the frequent reading. bifonia reads the verb only on a cue. The cue is a past participle after it (*fora decidido*), an enclitic pronoun on it (*fora-lhe dito*), or a pronoun, relative, *se* or negation right before it (*ela fora rica*, *o homem que fora*).

Infopédia lists *fora* as the pluperfect of *ir* and of *ser*, but it gives a pronunciation only for the adverb and the preposition (ˈfɔrɐ). The verb IPA therefore comes from the spelling norms. The Formulário Ortográfico 1943, rule 14.ª, writes "fôra (v.) e fora (adv., interj. ou s. m.)". The Acordo Ortográfico 1945 writes "fora (ô), flexão de ser e ir, e fora (ó), advérbio, interjeição e substantivo". Priberam gives the adverb as "fora |ó|", and Wiktionary gives the same two vowels for Portugal and Brazil.

[fora](https://www.infopedia.pt/dicionarios/lingua-portuguesa/fora) · [Priberam](https://dicionario.priberam.org/fora) · verb lemmas *ser*, *ir*

### forma

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| mould (NOUN) | ˈfoɾmɐ | fôrma | molde de cozedura ou modelagem («forma de bolo», «forma do pão», «forma de sapateiro», «forma do queijo»), baking mould, tin, pan | *A fôrma do bolo de mel é redonda.* |
| shape (VERB) | ˈfɔɾmɐ | fórma | figura, configuração, modo, maneira, formato, condição física e formatura/alinhamento militar, também 3.ª pessoa de *formar* | *Desta fórma é mais fácil.* / *O sol fórma colunas de ar quente.* |

For non-native speakers: only the baking-mould sense takes closed-o («forma de bolo» = molde, fechado). The feitio/shape sense, "desta forma", "forma geométrica", "forma de vida", and the military formatura are all open-o. The compound **pão-de-forma** (sandwich loaf) is always closed-o.

[forma](https://www.infopedia.pt/dicionarios/lingua-portuguesa/forma) · verb lemma *formar*

### gosto

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| taste (NOUN) | ˈgoʃtu | gôsto | sabor, preferência estética, taste, flavour, preference, liking | *Tem um gôsto refinado para música.* |
| like (VERB) | ˈgɔʃtu | gósto | 1.ª pessoa de *gostar*, I like | *Gósto muito de música clássica.* |

[gosto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/gosto) · verb lemma *gostar*

### gozo

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| enjoyment (NOUN) | ˈgozu | gôzo | prazer, fruição, zombaria, «em gozo de licença», (legal) possession, use | *Está no gôzo das suas faculdades mentais.* |
| enjoy (VERB) | ˈgɔzu | gózo | 1.ª pessoa de *gozar* (desfrutar ou troçar), I enjoy / I mock | *Gózo de boa saúde.* |

For non-native speakers: the verb *gozar* has a vulgar connotation in some dialects. Context matters.

[gozo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/gozo) · verb lemma *gozar*

### jogo

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| game (NOUN) | ˈʒoɡu | jôgo | atividade lúdica, partida, conjunto de peças, game, match, play | *O jôgo de futebol foi emocionante.* |
| play (VERB) | ˈʒɔɡu | jógo | 1.ª pessoa de *jogar*, I play | *Jógo xadrez aos fins de semana.* |

For non-native speakers: a high-frequency word. The NOUN is far more common in text.

[jogo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/jogo) · verb lemma *jogar*

### molho

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| sauce (NOUN) | ˈmoʎu | môlho | condimento líquido («molho de tomate», «molho béchamel»), sauce, gravy | *O môlho de tomate ficou delicioso.* |
| soaking (NOUN) | ˈmoʎu | môlho | imersão em líquido («de molho», em remojo) | *Deixou o feijão de môlho durante a noite inteira.* |
| bundle (VERB) | ˈmɔʎu | mólho | feixe/molho (de chaves, palha), também 1.ª pessoa de *molhar* | *Trouxe um mólho de chaves.* |

For non-native speakers: open-o covers a bunch or bundle ("um mólho de chaves") and the verb "I soak/drench" (*molho os pés*). The idiom "de molho" (soaking) has closed o, as the sauce does.

[molho](https://www.infopedia.pt/dicionarios/lingua-portuguesa/molho) · verb lemma *molhar*

### olho

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| eye (NOUN) | ˈoʎu | ôlho | órgão da visão, «olho da agulha», «olhos de gordura», eye | *O ôlho esquerdo ficou vermelho.* |
| look (VERB) | ˈɔʎu | ólho | 1.ª pessoa de *olhar*, I look at / I watch | *Ólho sempre antes de atravessar.* |

For non-native speakers: a high-frequency word. The NOUN is far more common.

[olho](https://www.infopedia.pt/dicionarios/lingua-portuguesa/olho) · verb lemma *olhar*

### para

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| purpose (ADP) | ˈpɐɾɐ | para | preposição de destino, finalidade, beneficiário (A átono), to, for, towards | *Vou para casa.* |
| stop (VERB) | ˈpaɾɐ | pára | 3.ª pessoa de *parar* (A tónico), stops, halts | *O autocarro pára aqui.* |

For non-native speakers: "pára a medicação" (stops the medication) looks identical locally to "para a casa" (to the house). A sequence model is needed to distinguish these reliably.

[para](https://www.infopedia.pt/dicionarios/lingua-portuguesa/para) · verb lemma *parar*

### pelo

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| by_the (ADP) | ˈpɨlu | pelo | contração *por + o* (schwa, átono), by, through, along | *Passou pelo parque.* |
| hair (NOUN) | ˈpelu | pêlo | pelo/pelagem de animal ou pessoa (E fechado, tónico), body hair, fur, coat | *O gato perdeu muito pêlo.* |
| peel (VERB) | ˈpɛlu | pélo | 1.ª pessoa de *pelar* (descascar) (E aberto, tónico), I peel / I skin | *Pélo as batatas antes de cozinhar.* |

For non-native speakers: the ADP reading is overwhelmingly the most common.

[pelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/pelo) · verb lemma *pelar*

### peso

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| weight (NOUN) | ˈpezu | pêso | grandeza física, carga, moeda, weight, burden, currency | *O pêso da mochila era enorme.* |
| weigh (VERB) | ˈpɛzu | péso | 1.ª pessoa de *pesar*, I weigh | *Péso-me todas as manhãs.* |

For non-native speakers: also used figuratively, as in "péso as consequências" ("I weigh the consequences").

[peso](https://www.infopedia.pt/dicionarios/lingua-portuguesa/peso) · verb lemma *pesar*

### porto

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| harbour (NOUN) | ˈpoɾtu | pôrto | porto marítimo, vinho do Porto, port, harbour | *O navio entrou no pôrto ao amanhecer.* |
| carry (VERB) | ˈpɔɾtu | pórto | 1.ª pessoa de *portar/portar-se* (comportar-se, transportar), I dock / I behave | *Pórto-me sempre bem em reuniões formais.* |

For non-native speakers: the proper noun "Porto" (the city) is always stressed as a NOUN.

[porto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/porto) · verb lemma *portar*

### posto

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| station (NOUN) | ˈpoʃtu | pôsto | cargo, função, posto de gasolina/saúde/fronteira, post, position, station | *O pôsto de saúde fica ao fundo da rua.* |
| post (VERB) | ˈpɔʃtu | pósto | 1.ª pessoa de *postar* (enviar pelo correio, publicar, estacionar), I post/upload | *Pósto fotos de viagem nas redes sociais.* |

For non-native speakers: the participle of *pôr* («foi posto», «colocado») shares the closed-o NOUN pronunciation (ˈpoʃtu) and is not heterophonic.

[posto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/posto) · verb lemma *postar*

### rego

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| furrow (NOUN) | ˈʁeɡu | rêgo | canal de irrigação, vala, irrigation ditch, furrow, groove | *O rêgo de irrigação atravessa toda a herdade.* |
| water (VERB) | ˈʁɛɡu | régo | 1.ª pessoa de *regar*, I water / I irrigate | *Régo o jardim ao fim do dia.* |

For non-native speakers: agricultural vocabulary, common in Alentejo and other farming regions.

[rego](https://www.infopedia.pt/dicionarios/lingua-portuguesa/rego) · verb lemma *regar*

### seco

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| dry (ADJ) | ˈseku | sêco | sem humidade, (vinho) não doce, austero, dry | *O clima é sêco no verão.* |
| dry_vb (VERB) | ˈsɛku | séco | 1.ª pessoa de *secar* (enxugar), I dry | *Séco a loiça depois de lavar.* |

For non-native speakers: predicative use ("está seco") is ADJ. Sentence-initial without a preceding article often means VERB.

[seco](https://www.infopedia.pt/dicionarios/lingua-portuguesa/seco) · verb lemma *secar*

### sede

Both senses are **nouns**. They are distinguished by meaning, not by POS.

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| thirst (NOUN) | ˈsedɨ | sêde | sede física ou figurada: «tenho sede», «matar a sede», «sede de poder», thirst | *Tenho muita sêde depois do exercício.* |
| seat (NOUN) | ˈsɛdɨ | séde | sede social de organização ou instituição («a sede da empresa», «na sede do partido»), headquarters, seat | *A séde da empresa fica em Lisboa.* |

For non-native speakers: the two senses share a POS (19 roster words have such a pair), so they are separated by meaning cues (`sede de X` → thirst, `sede da empresa` → seat) rather than by grammar.

[sede](https://www.infopedia.pt/dicionarios/lingua-portuguesa/sede)

### sobre

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| about (ADP) | ˈsobɾɨ | sobre | preposição *acerca de / em cima de*, about, on, over | *Falaram sobre o projecto.* |
| sail (NOUN) | ˈsobɾɨ | sôbre | náutica: vela alta de um navio (rare, mesma pronúncia que a preposição) | *Içaram o sôbre ao largar do porto.* |
| leftover (VERB) | ˈsɔbɾɨ | sóbre | presente do conjuntivo / imperativo de *sobrar* (restar): «espero que sobre», is left over | *Sóbre sempre pão ao jantar.* |

For non-native speakers: the `about` and `sail` senses share the same IPA (ˈsobɾɨ, closed-o). The phonetically relevant distinction is about/sail vs leftover. The `sail` sense is distinct from *sobra* (surplus/excedente), a different word.

[sobre](https://www.infopedia.pt/dicionarios/lingua-portuguesa/sobre) · verb lemma *sobrar*

### tola

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| foolish (ADJ) | ˈtolɐ | tôla | parva, idiota, inclui usos substantivados «a tola = a parva», silly, foolish (feminine) | *Que ideia tôla!* |
| head (NOUN) | ˈtɔlɐ | tóla | coloquial: cabeça («bater com a tola»), também madeira de tola, head/skull, tola hardwood | *Bateu com a tóla na prateleira.* |

For non-native speakers: head-action verbs and locatives ("na tola") signal the NOUN. Copular or exclamative use signals the ADJ.

[tola](https://www.infopedia.pt/dicionarios/lingua-portuguesa/tola)

### torre

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| tower (NOUN) | ˈtoʁɨ | tôrre | construção elevada, peça de xadrez, tower (building, chess piece) | *A tôrre de Belém é um monumento histórico.* |
| roast (VERB) | ˈtɔʁɨ | tórre | conjuntivo de *torrar* (tostar): «para que tórre», (that) it toasts/roasts | *Quer que o pão tórre bem antes de servir.* |

For non-native speakers: the NOUN reading is overwhelmingly more common.

[torre](https://www.infopedia.pt/dicionarios/lingua-portuguesa/torre) · verb lemma *torrar*

### transtorno

| Sense (pos) | IPA | Diacritized | Meaning | Example |
|-------------|-----|-------------|---------|---------|
| disorder (NOUN) | tɾɐ̃ʃˈtoɾnu | transtôrno | perturbação mental, contratempo, inconvenience, disruption, (medical) disorder | *O transtôrno causado pela greve foi enorme.* |
| upset (VERB) | tɾɐ̃ʃˈtɔɾnu | transtórno | 1.ª pessoa de *transtornar* (perturbar), I disrupt / I disturb | *Transtórno os planos quando chego tarde.* |

For non-native speakers: the NOUN is far more common, especially in everyday speech and clinical contexts.

[transtorno](https://www.infopedia.pt/dicionarios/lingua-portuguesa/transtorno) · verb lemma *transtornar*

---

## Extended roster

Each entry is a noun/adjective with a closed stressed vowel paired with the matching verb's open vowel (Infopédia-validated).

| Word | pos | IPA contrast | Infopédia |
|------|-----|--------------|-----------|
| abono | NOUN/VERB | ɐˈbonu (closed) vs ɐˈbɔnu (open) | [abono](https://www.infopedia.pt/dicionarios/lingua-portuguesa/abono) |
| aborto | NOUN/VERB | ɐˈboɾtu (closed) vs ɐˈbɔɾtu (open) | [aborto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/aborto) |
| abrolho | NOUN/VERB | ɐˈbɾoʎu (closed) vs ɐˈbɾɔʎu (open) | [abrolho](https://www.infopedia.pt/dicionarios/lingua-portuguesa/abrolho) |
| aceno | NOUN/VERB | ɐˈsenu (closed) vs ɐˈsɛnu (open) | [aceno](https://www.infopedia.pt/dicionarios/lingua-portuguesa/aceno) |
| adorno | NOUN/VERB | ɐˈdoɾnu (closed) vs ɐˈdɔɾnu (open) | [adorno](https://www.infopedia.pt/dicionarios/lingua-portuguesa/adorno) |
| almoço | NOUN/VERB | ɐɫˈmosu (closed) vs ɐɫˈmɔsu (open) | [almoço](https://www.infopedia.pt/dicionarios/lingua-portuguesa/almoço) |
| apego | NOUN/VERB | ɐˈpeɡu (closed) vs ɐˈpɛɡu (open) | [apego](https://www.infopedia.pt/dicionarios/lingua-portuguesa/apego) |
| apelo | NOUN/VERB | ɐˈpelu (closed) vs ɐˈpɛlu (open) | [apelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/apelo) |
| aperto | NOUN/VERB | ɐˈpeɾtu (closed) vs ɐˈpɛɾtu (open) | [aperto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/aperto) |
| arremedo | NOUN/VERB | ɐʁɨˈmedu (closed) vs ɐʁɨˈmɛdu (open) | [arremedo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/arremedo) |
| arremesso | NOUN/VERB | ɐʁɨˈmesu (closed) vs ɐʁɨˈmɛsu (open) | [arremesso](https://www.infopedia.pt/dicionarios/lingua-portuguesa/arremesso) |
| arrepelo | NOUN/VERB | ɐʁɨˈpelu (closed) vs ɐʁɨˈpɛlu (open) | [arrepelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/arrepelo) |
| arrojo | NOUN/VERB | ɐˈʁoʒu (closed) vs ɐˈʁɔʒu (open) | [arrojo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/arrojo) |
| arroto | NOUN/VERB | ɐˈʁotu (closed) vs ɐˈʁɔtu (open) | [arroto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/arroto) |
| atropelo | NOUN/VERB | ɐtɾuˈpelu (closed) vs ɐtɾuˈpɛlu (open) | [atropelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/atropelo) |
| azedo | NOUN/VERB | ɐˈzedu (closed) vs ɐˈzɛdu (open) | [azedo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/azedo) |
| cerco | NOUN/VERB | ˈseɾku (closed) vs ˈsɛɾku (open) | [cerco](https://www.infopedia.pt/dicionarios/lingua-portuguesa/cerco) |
| choco | ADJ/NOUN/VERB | ˈʃoku (closed) vs ˈʃɔku (open) | [choco](https://www.infopedia.pt/dicionarios/lingua-portuguesa/choco) |
| cobro | NOUN/VERB | ˈkobɾu (closed) vs ˈkɔbɾu (open) | [cobro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/cobro) |
| colmo | NOUN/VERB | ˈkoɫmu (closed) vs ˈkɔɫmu (open) | [colmo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/colmo) |
| conforto | NOUN/VERB | kõˈfoɾtu (closed) vs kõˈfɔɾtu (open) | [conforto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/conforto) |
| congelo | NOUN/VERB | kõˈʒelu (closed) vs kõˈʒɛlu (open) | [congelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/congelo) |
| consolo | NOUN/VERB | kõˈsolu (closed) vs kõˈsɔlu (open) | [consolo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/consolo) |
| contorno | NOUN/VERB | kõˈtoɾnu (closed) vs kõˈtɔɾnu (open) | [contorno](https://www.infopedia.pt/dicionarios/lingua-portuguesa/contorno) |
| decoro | NOUN/VERB | dɨˈkoɾu (closed) vs dɨˈkɔɾu (open) | [decoro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/decoro) |
| degelo | NOUN/VERB | dɨˈʒelu (closed) vs dɨˈʒɛlu (open) | [degelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/degelo) |
| desacordo | NOUN/VERB | dɨzɐˈkoɾdu (closed) vs dɨzɐˈkɔɾdu (open) | [desacordo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desacordo) |
| desafogo | NOUN/VERB | dɨzɐˈfoɡu (closed) vs dɨzɐˈfɔɡu (open) | [desafogo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desafogo) |
| desaforo | NOUN/VERB | dɨzɐˈfoɾu (closed) vs dɨzɐˈfɔɾu (open) | [desaforo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desaforo) |
| desapego | NOUN/VERB | dɨzɐˈpeɡu (closed) vs dɨzɐˈpɛɡu (open) | [desapego](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desapego) |
| desassossego | NOUN/VERB | dɨzɐsuˈseɡu (closed) vs dɨzɐsuˈsɛɡu (open) | [desassossego](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desassossego) |
| desconforto | NOUN/VERB | dɨʃkõˈfoɾtu (closed) vs dɨʃkõˈfɔɾtu (open) | [desconforto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desconforto) |
| desconsolo | NOUN/VERB | dɨʃkõˈsolu (closed) vs dɨʃkõˈsɔlu (open) | [desconsolo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desconsolo) |
| desdobro | NOUN/VERB | dɨʒˈdobɾu (closed) vs dɨʒˈdɔbɾu (open) | [desdobro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desdobro) |
| desempeno | NOUN/VERB | dɨzẽˈpenu (closed) vs dɨzẽˈpɛnu (open) | [desempeno](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desempeno) |
| desemperro | NOUN/VERB | dɨzẽˈpeʁu (closed) vs dɨzẽˈpɛʁu (open) | [desemperro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desemperro) |
| desempeço | NOUN/VERB | dɨzẽˈpesu (closed) vs dɨzẽˈpɛsu (open) | [desempeço](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desempeço) |
| desemprego | NOUN/VERB | dɨzẽˈpɾeɡu (closed) vs dɨzẽˈpɾɛɡu (open) | [desemprego](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desemprego) |
| desenredo | NOUN/VERB | dɨzẽˈʁedu (closed) vs dɨzẽˈʁɛdu (open) | [desenredo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desenredo) |
| desespero | NOUN/VERB | dɨzɨʃˈpeɾu (closed) vs dɨzɨʃˈpɛɾu (open) | [desespero](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desespero) |
| desgelo | NOUN/VERB | dɨˈʒelu (closed) vs dɨˈʒɛlu (open) | [desgelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desgelo) |
| desgosto | NOUN/VERB | dɨʒˈɡoʃtu (closed) vs dɨʒˈɡɔʃtu (open) | [desgosto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desgosto) |
| desmantelo | NOUN/VERB | dɨʒmɐ̃ˈtelu (closed) vs dɨʒmɐ̃ˈtɛlu (open) | [desmantelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desmantelo) |
| despego | NOUN/VERB | dɨʃˈpeɡu (closed) vs dɨʃˈpɛɡu (open) | [despego](https://www.infopedia.pt/dicionarios/lingua-portuguesa/despego) |
| despojo | NOUN/VERB | dɨsˈpoʒu (closed) vs dɨsˈpɔʒu (open) | [despojo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/despojo) |
| desprezo | NOUN/VERB | dɨʃˈpɾezu (closed) vs dɨʃˈpɾɛzu (open) | [desprezo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desprezo) |
| destroço | NOUN/VERB | dɨʃˈtɾosu (closed) vs dɨʃˈtɾɔsu (open) | [destroço](https://www.infopedia.pt/dicionarios/lingua-portuguesa/destroço) |
| desvelo | NOUN/VERB | dɨʒˈvelu (closed) vs dɨʒˈvɛlu (open) | [desvelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/desvelo) |
| dobro | NOUN/VERB | ˈdobɾu (closed) vs ˈdɔbɾu (open) | [dobro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/dobro) |
| domo | NOUN/VERB | ˈdomu (closed) vs ˈdɔmu (open) | [domo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/domo) |
| empeno | NOUN/VERB | ẽˈpenu (closed) vs ẽˈpɛnu (open) | [empeno](https://www.infopedia.pt/dicionarios/lingua-portuguesa/empeno) |
| emperro | NOUN/VERB | ẽˈpeʁu (closed) vs ẽˈpɛʁu (open) | [emperro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/emperro) |
| emprego | NOUN/VERB | ẽˈpɾeɡu (closed) vs ẽˈpɾɛɡu (open) | [emprego](https://www.infopedia.pt/dicionarios/lingua-portuguesa/emprego) |
| encosto | NOUN/VERB | ẽˈkoʃtu (closed) vs ẽˈkɔʃtu (open) | [encosto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/encosto) |
| engodo | NOUN/VERB | ẽˈɡodu (closed) vs ẽˈɡɔdu (open) | [engodo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/engodo) |
| enredo | NOUN/VERB | ẽˈʁedu (closed) vs ẽˈʁɛdu (open) | [enredo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/enredo) |
| entorno | NOUN/VERB | ẽˈtoɾnu (closed) vs ẽˈtɔɾnu (open) | [entorno](https://www.infopedia.pt/dicionarios/lingua-portuguesa/entorno) |
| erro | NOUN/VERB | ˈeʁu (closed) vs ˈɛʁu (open) | [erro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/erro) |
| esboço | NOUN/VERB | ɨʒˈbosu (closed) vs ɨʒˈbɔsu (open) | [esboço](https://www.infopedia.pt/dicionarios/lingua-portuguesa/esboço) |
| escabelo | NOUN/VERB | ɨʃkɐˈbelu (closed) vs ɨʃkɐˈbɛlu (open) | [escabelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/escabelo) |
| escorço | NOUN/VERB | ɨʃˈkoɾsu (closed) vs ɨʃˈkɔɾsu (open) | [escorço](https://www.infopedia.pt/dicionarios/lingua-portuguesa/escorço) |
| esforço | NOUN/VERB | ɨʃˈfoɾsu (closed) vs ɨʃˈfɔɾsu (open) | [esforço](https://www.infopedia.pt/dicionarios/lingua-portuguesa/esforço) |
| esmero | NOUN/VERB | ɨʒˈmeɾu (closed) vs ɨʒˈmɛɾu (open) | [esmero](https://www.infopedia.pt/dicionarios/lingua-portuguesa/esmero) |
| espeto | NOUN/VERB | ɨʃˈpetu (closed) vs ɨʃˈpɛtu (open) | [espeto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/espeto) |
| estofo | NOUN/VERB | ɨʃˈtofu (closed) vs ɨʃˈtɔfu (open) | [estofo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/estofo) |
| forro | NOUN/VERB | ˈfoʁu (closed) vs ˈfɔʁu (open) | [forro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/forro) |
| fosso | NOUN/VERB | ˈfosu (closed) vs ˈfɔsu (open) | [fosso](https://www.infopedia.pt/dicionarios/lingua-portuguesa/fosso) |
| gelo | NOUN/VERB | ˈʒelu (closed) vs ˈʒɛlu (open) | [gelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/gelo) |
| golfo | NOUN/VERB | ˈɡoɫfu (closed) vs ˈɡɔɫfu (open) | [golfo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/golfo) |
| governo | NOUN/VERB | ɡuˈveɾnu (closed) vs ɡuˈvɛɾnu (open) | [governo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/governo) |
| jorro | NOUN/VERB | ˈʒoʁu (closed) vs ˈʒɔʁu (open) | [jorro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/jorro) |
| logro | NOUN/VERB | ˈloɡɾu (closed) vs ˈlɔɡɾu (open) | [logro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/logro) |
| novelo | NOUN/VERB | nuˈvelu (closed) vs nuˈvɛlu (open) | [novelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/novelo) |
| reboco | NOUN/VERB | ʁɨˈboku (closed) vs ʁɨˈbɔku (open) | [reboco](https://www.infopedia.pt/dicionarios/lingua-portuguesa/reboco) |
| redobro | NOUN/VERB | ʁɨˈdobɾu (closed) vs ʁɨˈdɔbɾu (open) | [redobro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/redobro) |
| reforço | NOUN/VERB | ʁɨˈfoɾsu (closed) vs ʁɨˈfɔɾsu (open) | [reforço](https://www.infopedia.pt/dicionarios/lingua-portuguesa/reforço) |
| relevo | NOUN/VERB | ʁɨˈlevu (closed) vs ʁɨˈlɛvu (open) | [relevo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/relevo) |
| repelo | NOUN/VERB | ʁɨˈpelu (closed) vs ʁɨˈpɛlu (open) | [repelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/repelo) |
| retorno | NOUN/VERB | ʁɨˈtoɾnu (closed) vs ʁɨˈtɔɾnu (open) | [retorno](https://www.infopedia.pt/dicionarios/lingua-portuguesa/retorno) |
| rogo | NOUN/VERB | ˈʁoɡu (closed) vs ˈʁɔɡu (open) | [rogo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/rogo) |
| rola | NOUN/VERB | ˈɾolɐ (closed) vs ˈɾɔlɐ (open) | [rola](https://www.infopedia.pt/dicionarios/lingua-portuguesa/rola) |
| rolo | NOUN/VERB | ˈʁolu (closed) vs ˈʁɔlu (open) | [rolo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/rolo) |
| selo | NOUN/VERB | ˈselu (closed) vs ˈsɛlu (open) | [selo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/selo) |
| sobro | NOUN/VERB | ˈsobɾu (closed) vs ˈsɔbɾu (open) | [sobro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/sobro) |
| soco | NOUN/VERB | ˈsoku (closed) vs ˈsɔku (open) | [soco](https://www.infopedia.pt/dicionarios/lingua-portuguesa/soco) |
| soldo | NOUN/VERB | ˈsoɫdu (closed) vs ˈsɔɫdu (open) | [soldo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/soldo) |
| solto | NOUN/VERB | ˈsoɫtu (closed) vs ˈsɔɫtu (open) | [solto](https://www.infopedia.pt/dicionarios/lingua-portuguesa/solto) |
| sopeso | NOUN/VERB | suˈpezu (closed) vs suˈpɛzu (open) | [sopeso](https://www.infopedia.pt/dicionarios/lingua-portuguesa/sopeso) |
| sopro | NOUN/VERB | ˈsopɾu (closed) vs ˈsɔpɾu (open) | [sopro](https://www.infopedia.pt/dicionarios/lingua-portuguesa/sopro) |
| sossego | NOUN/VERB | suˈseɡu (closed) vs suˈsɛɡu (open) | [sossego](https://www.infopedia.pt/dicionarios/lingua-portuguesa/sossego) |
| tempero | NOUN/VERB | tẽˈpeɾu (closed) vs tẽˈpɛɾu (open) | [tempero](https://www.infopedia.pt/dicionarios/lingua-portuguesa/tempero) |
| toco | NOUN/VERB | ˈtoku (closed) vs ˈtɔku (open) | [toco](https://www.infopedia.pt/dicionarios/lingua-portuguesa/toco) |
| toldo | NOUN/VERB | ˈtoɫdu (closed) vs ˈtɔɫdu (open) | [toldo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/toldo) |
| topo | NOUN/VERB | ˈtopu (closed) vs ˈtɔpu (open) | [topo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/topo) |
| torno | NOUN/VERB | ˈtoɾnu (closed) vs ˈtɔɾnu (open) | [torno](https://www.infopedia.pt/dicionarios/lingua-portuguesa/torno) |
| troco | NOUN/VERB | ˈtɾoku (closed) vs ˈtɾɔku (open) | [troco](https://www.infopedia.pt/dicionarios/lingua-portuguesa/troco) |
| zelo | NOUN/VERB | ˈzelu (closed) vs ˈzɛlu (open) | [zelo](https://www.infopedia.pt/dicionarios/lingua-portuguesa/zelo) |

## Diacritic-collapse and noun/noun pairs

These are written identically once the distinguishing accent is dropped in informal text (acute = open, circumflex = closed). The first four are **noun/noun pairs** a POS tagger cannot separate. They are resolved by meaning cues, joining the POS-ambiguous set `{sede, molho, corte, forma, tola, bola, cor, lobo, polo}`. The last three are deverbal noun/verb pairs.

| word | readings (open ɔ/ɛ · closed o/e) | resolver cue |
|---|---|---|
| bola | ball ˈbɔlɐ (*bóla*) · *bôla* bread/cake ˈbolɐ | baking/charcuterie context → loaf |
| cor | "de cor" = by heart ˈkɔɾ (*cór*) · colour ˈkoɾ (*côr*) | "de cor" + a knowing/reciting verb → by_heart |
| lobo | lobe ˈlɔbu (*lóbo*) · wolf ˈlobu (*lôbo*) | anatomical context (orelha, pulmão…) → lobe |
| polo | pole/sport ˈpɔlu (*pólo*) · young bird of prey ˈpolu (*pôlo*) | falconry context → fledgling |
| renovo | I renew ʁɨˈnɔvu (verb) · shoot/sprout ʁɨˈnovu (noun) | POS (deverbal) |
| soma | sums ˈsɔmɐ (verb) · sum/total ˈsomɐ (noun) | POS (deverbal) |
| força | forces ˈfɔɾsɐ (verb) · strength ˈfoɾsɐ (noun) | POS (deverbal) |

`bola`/`bôla` is the canonical example of the class.

## Sentence-initial nouns, list items and *sobre*

These rules keep a noun or a preposition closed where the scorer would read a verb. Each rule is in code and has a test row in `tests/test_sentence_initial_noun.py`.

- *sobre ambos/ambas*: *ambos* and *ambas* after *sobre* count as a determiner, so *sobre ambas as pernas* is the preposition (no mark).
- A sentence-initial roster word before *do*, *da*, *dos* or *das* is the noun when it is in `initial_nouns.voc`: *jogo*, *conforto*, *reforço*, *governo*, *emprego*, *erro*, *esforço*, *peso*, *almoço*, *abono*, *desemprego*, *desconforto* (*Jogo do Flamengo*, *Reforço do policiamento*). Any other word keeps the verb reading (*Apelo da sentença*, *Arroto da beleza*), and so does a word of the list before *do que* (*Almoço do que sobrou*). Before *de* the noun rules decide. A verb of the list with a place or a fixed phrase after it reads as the noun (*Jogo da varanda as chaves*, *Erro do começo ao fim*): the test file holds these sentences as known misses.
- A sentence-initial roster word before *e* is the noun when the phrase after *e* is a noun: *mais*, *muito*, *muita*, *muitos* or *muitas* stands before the next word, or that word ends in *-dade*, *-ção*, *-ções*, *-são*, *-sões*, *-mento*, *-mentos*, *-agem*, *-eza*, *-ismo*, *-ência*, *-ância*, *-ura* or *-ez*, and it is no verb form (*Conforto e mais praticidade*, *Gosto e qualidade em cada detalhe*). *Jogo e ganho sempre* and *Acordo e tomo café* stay verbs.
- A list item is the noun when the list repeats one word at least three times after *tem*, *têm*, *há*, *existe*, *existem*, *havia*, *tinha* or *tinham*: the first occurrence stands right after that verb, each later occurrence follows a comma or *e*, a preposition follows each occurrence, no word that opens a clause (*que*, *quem*, *quando*, *onde*, *se*, *eu*, *porque*, *como*) and no sentence mark stands in the list, and no verb form follows a later *e* (*Tem jogo com X, jogo para Y e jogo para Z*). A list with fewer occurrences keeps the reading of the other rules: *Há anos, jogo com os mesmos amigos*, *Tem jogo de futebol, jogo para ganhar* and *Tem jogo de cartas, jogo com eles e depois saio* stay verbs, and so does the second item of *Há jogo para adultos, jogo para crianças e muita diversão*.
- *sede* is thirst when the word before it is a form of *ter*, *sentir* or *passar* (`sede_have_verbs.voc`), no seat noun is within three words, the next word is not *em*, *no*, *na*, *nos*, *nas*, *da*, *do*, *das* or *dos*, and *de* with a determiner does not follow (*tenho sede de vencer*). *A empresa tem sede em Lisboa* and *a organização tem sede de operações em Paris* keep the seat reading. *O clube tem sede própria* reads as thirst.

## What makes a spelling pair heterophonic

A *noun (closed) / verb (open)* spelling pair is genuinely **heterophonic** when both of these phonological conditions hold.

1. **Only -AR verbs open the stem vowel in the 1st person singular.** In European Portuguese the rhizotonic (stressed-stem) present forms of **-ar** verbs open the stem vowel (jogar → *jogo* /ˈʒɔɡu/), so the verb contrasts with the closed-vowel noun. **-er / -ir** verbs keep the 1sg **closed** (morrer → *morro* /ˈmoʁu/, identical to the noun, correr → *corro*, socorrer → *socorro*), so a deverbal noun paired with an **-er/-ir** verb has no contrast (for example *morro, socorro, escolho, corro, sorvo*). The infinitive-vs-noun pair *colher* is a separate, valid case.
2. **/e/ before a palatal (ʃ ʒ ʎ ɲ) diphthongises to [ɐj] in both readings, so there is no contrast.** *fecho* (noun) and *eu fecho* (verb) are both [ˈfɐjʃu]/[ˈfeʃu], never *"fécho"*. Infopedia marks these with the `(j)` glide. The -echo / -ejo / -elho / -enho families are therefore not heterophonic (for example *fecho, desejo, espelho, despejo, festejo, manejo, gracejo, arpejo, ensejo, desfecho, empenho, desempenho, desdenho*). **/o/ before a palatal opens normally** (olho /ˈoʎu/ vs /ˈɔʎu/), so *arrojo, jorro, despojo, abrolho* do contrast and are heterophonic.

Two further patterns produce no contrast: a noun whose stressed vowel is already **open** (colo ˈkɔlu, cego ˈsɛɡu, prego ˈpɾɛɡu), and a stressed vowel that is **nasal** (conto, ponto, desconto, since õ has no open/closed contrast).

## Sources for the two readings

The *Pequeno Vocabulário Ortográfico da Língua Portuguesa* of the Academia Brasileira de Letras (1943, [scan on Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Pequeno_Vocabul%C3%A1rio_Ortogr%C3%A1fico_da_L%C3%ADngua_Portuguesa_(1943).pdf)) shows the contrast for 124 of the 132 words. Three clauses of its Formulário make that possible:

- Instruction 7.º registers a meaning, with a cross-reference, for "homógrafos heterofônicos, — mas não dos homógrafos perfeitos, —". So an entry such as *sôlto, adj. e s. m./Cf. solto, do v. soltar.* lists the two readings as different.
- Rule 14.ª puts a circumflex on the closed *e* or *o* of such a word: "acêrto (s. m.) e acerto (v.)", "côrte, côrtes (s. f.) e corte, cortes (v.)", "fôra (v.) e fora (adv., interj. ou s. m.)", "sôbre (prep.) e sobre (v.)". Its Observação 1.ª covers pêlo, pôlo and pôr.
- Rule 15.ª puts an acute accent on the open vowel of such a word, as in pára, pélo and pólo.

The table gives the PDF page of the Commons scan that holds the entry. Where the entry marks a vowel with an accent, the accent agrees with the vowel that `heterophonic_homographs.csv` gives that reading.

| word | page | word | page | word | page | word | page |
|---|---:|---|---:|---|---:|---|---:|
| aborto | 57 | abrolho | 59 | acerto | 69 | acordo | 77 |
| adorno | 90 | almoço | 128 | apego | 185 | apelo | 186 |
| aperto | 187 | arremedo | 215 | arremesso | 215 | arrepelo | 215 |
| arrojo | 217 | arroto | 218 | atropelo | 238 | azedo | 250 |
| cerco | 373 | cerro | 375 | choco | 385 | choro | 385 |
| cobro | 405 | colher | 411 | colmo | 412 | começo | 415 |
| conforto | 426 | congelo | 426 | conserto | 429 | consolo | 430 |
| contorno | 433 | cor | 440 | coro | 444 | corte | 447 |
| decoro | 476 | degelo | 478 | desacordo | 487 | desafogo | 488 |
| desaforo | 488 | desapego | 490 | desassossego | 492 | desconforto | 497 |
| desconsolo | 498 | desdobro | 500 | desemperro | 502 | desempeço | 501 |
| desemprego | 502 | desenredo | 505 | desespero | 507 | desgelo | 508 |
| desgosto | 509 | desmantelo | 512 | despego | 516 | despojo | 517 |
| desprezo | 518 | destroço | 522 | desvelo | 523 | dobro | 542 |
| emperro | 569 | emprego | 570 | encosto | 578 | engodo | 585 |
| enredo | 588 | erro | 608 | esboço | 609 | escabelo | 610 |
| escorço | 617 | esforço | 622 | esmero | 625 | espeto | 631 |
| estofo | 647 | fora | 702 | forma | 703 | forro | 705 |
| força | 703 | fosso | 706 | gelo | 733 | golfo | 744 |
| gosto | 747 | governo | 747 | gozo | 747 | jogo | 848 |
| jorro | 848 | lobo | 884 | logro | 885 | molho | 952 |
| novelo | 989 | olho | 1002 | para | 1033 | pelo | 1051 |
| peso | 1065 | polo | 1090 | porto | 1095 | posto | 1097 |
| reboco | 1146 | redobro | 1152 | reforço | 1155 | rego | 1157 |
| relevo | 1159 | renovo | 1163 | repelo | 1164 | retorno | 1173 |
| rogo | 1183 | rola | 1183 | rolo | 1183 | seco | 1209 |
| sede | 1210 | selo | 1212 | sobre | 1235 | sobro | 1237 |
| soco | 1238 | soldo | 1239 | solto | 1241 | sopeso | 1242 |
| sopro | 1243 | sossego | 1244 | tempero | 1274 | toco | 1289 |
| tola | 1289 | toldo | 1289 | topo | 1291 | torno | 1293 |
| torre | 1294 | transtorno | 1301 | troco | 1314 | zelo | 1367 |

The vocabulary does not settle eight words:

- *bola*: the vocabulary has no *bôla*. Infopédia prints both readings, ball /ˈbɔlɐ/ and the bread /ˈbolɐ/ (`bifonia/data/infopedia_pt.csv` holds the definitions of both).
- *abono, aceno, desempeno, domo, empeno, soma*: the vocabulary gives the noun with no circumflex and the verb with no cross-reference, so it records no contrast. Infopédia prints the closed vowel of the noun. The open vowel of the verb form has no source here yet.
- *entorno*: the vocabulary does not list the noun. Infopédia prints the closed vowel of the noun, and the open vowel of the verb form has no source here yet.

## Wiktionary-sourced pairs

Infopédia has no heterophone entry for these 14 words. Their readings come from the pt-BR and pt-PT lines of the Wiktionary (en) entry, and from the Priberam marks where the saved page shows them. Each pair has a noun with a closed vowel and a homographic verb form with an open vowel, except *este*.

| Word | Senses | IPA contrast | Source |
|------|--------|--------------|--------|
| apoio | support (noun) / back (verb) | ɐˈpoju for both in Portugal; aˈpoju (noun) vs aˈpɔju (verb) in Brazil | [apoio](https://en.wiktionary.org/wiki/apoio#Portuguese) |
| rodo | squeegee (noun) / turn (verb) | ˈʁodu (closed) vs ˈʁɔdu (open) | [rodo](https://en.wiktionary.org/wiki/rodo#Portuguese) |
| bolo | cake (noun) / devise (verb) | ˈbolu (closed) vs ˈbɔlu (open) | [bolo](https://en.wiktionary.org/wiki/bolo#Portuguese) |
| cerca | fence, *cerca de* (noun) / enclose (verb) | ˈseɾkɐ (closed) vs ˈsɛɾkɐ (open) | [cerca](https://en.wiktionary.org/wiki/cerca#Portuguese) |
| tropeço | stumble (noun) / trip (verb) | tɾuˈpesu (closed) vs tɾuˈpɛsu (open) | [tropeço](https://en.wiktionary.org/wiki/tropeço#Portuguese) |
| este | east (noun) / this (demonstrative) | ˈɛʃtɨ (open) vs ˈeʃtɨ (closed) | [este](https://en.wiktionary.org/wiki/este#Portuguese) |
| aposto | apposition (noun) / bet (verb) | ɐˈpoʃtu (closed) vs ɐˈpɔʃtu (open) | [aposto](https://en.wiktionary.org/wiki/aposto#Portuguese) |
| boto | dolphin (noun) / put (verb) | ˈbotu (closed) vs ˈbɔtu (open) | [boto](https://en.wiktionary.org/wiki/boto#Portuguese) |
| esgoto | sewer (noun) / drain (verb) | (i)ʒˈɡotu (closed) vs (i)ʒˈɡɔtu (open) | [esgoto](https://en.wiktionary.org/wiki/esgoto#Portuguese) |
| esposo | spouse (noun) / espouse (verb) | (i)ʃˈpozu (closed) vs (i)ʃˈpɔzu (open) | [esposo](https://en.wiktionary.org/wiki/esposo#Portuguese) |
| interesse | interest (noun) / concern (subjunctive of *interessar*) | ĩtɨˈɾesɨ (closed) vs ĩtɨˈɾɛsɨ (open) | [interesse](https://en.wiktionary.org/wiki/interesse#Portuguese) |
| modelo | model (noun) / mould (verb) | muˈdelu (closed) vs muˈdɛlu (open) | [modelo](https://en.wiktionary.org/wiki/modelo#Portuguese) |
| namoro | courtship (noun) / date (verb) | nɐˈmoɾu (closed) vs nɐˈmɔɾu (open) | [namoro](https://en.wiktionary.org/wiki/namoro#Portuguese) |
| nego | guy (noun, Brazilian) / deny (verb) | ˈneɡu (closed) vs ˈnɛɡu (open) | [nego](https://en.wiktionary.org/wiki/nego#Portuguese) |

The noun is the default of every pair except *este*. It gets the circumflex (*modêlo*, *cêrca*, *interêsse*), because the rules of orthography2ipa read a bare stressed *e* or *o* open. *apoio* and *bolo* stay unmarked, because orthography2ipa reads them closed. The verb gets the open mark only on a direct cue. A frame that cannot tell a noun from a verb gives no cue, and the word stays bare. Each cue is in `bifonia/verb_cue.py` and `bifonia/senses.py`:

- *eu* stands before the word, with only clitics and the adverbs *não*, *nunca*, *sempre*, *também*, *ainda* and *logo* between (*Eu também apoio*). A copula before *eu* (*Fui eu o apoio*) cancels the cue. The adverbs *já*, *só*, *até* and *mesmo* between *eu* and the word count only when an article, a quantifier, a clitic, a governed preposition or *que* follows the word (*Eu já apoio essa causa*, but *Eu até bolo fiz* is the noun).
- A hyphenated clitic follows the word (*apoio-as*). *bolo-rei* is a compound, not a cue.
- A pre-verbal adverb or negative stands right before the word, and the adverb phrase opens the clause: nothing, a punctuation mark, or *eu*, *e*, *mas*, *que*, *porque*, *quando* or *se* stands before it (*às*, *quase* and *nem* belong to the phrase). After a finite verb the adverb gives no cue (*Tem sempre bolo na casa*): *não*, *nunca*, *jamais*, *sempre*, *raramente*, *dificilmente*, *devagar*, *primeiro*, *sinceramente*, *geralmente*, *normalmente*, *frequentemente*, *lentamente* or *às vezes*. After it an article, a quantifier, a clitic, a governed preposition (*em*, *no*, *com*, *sem*, *para*, *por*, *a*, *ao*, *até*, *diante*, *perante* and their contractions, not *de*) or *que* follows the word (*Sempre bolo uma solução*, *Quase sempre tropeço nos cadarços*). After *não*, any other word that is no copula, auxiliary or *de*-form also counts for *aposto*, *boto* and *nego* only (`verb_negated_bare_object.voc`: *Não aposto dinheiro*), because *não* also negates a noun phrase (*Comprei pão e não bolo caseiro*). A noun follows the other adverbs too often (*Nunca modelo único*, *Nem sempre apoio financeiro*), so they take no bare noun or adjective. No article, quantifier or preposition, and not *pelo/pela/pelos/pelas*, may stand before the adverb (*o primeiro apoio*, *para sempre*, *pelo primeiro governo*).
- After *primeiro* only *o*, *os*, *as*, *um*, *uma*, *uns*, *umas* or a clitic other than *a* counts, and the word after that must not end in *-ar*, *-er*, *-ir* or *-or*. *um*, *uma*, *uns* and *umas* before a time noun are no complement (*Primeiro soco o alho* is the verb; *Primeiro erro a evitar*, *Primeiro jogo oficial* and *Primeiro jogo um ano depois da lesão* are the noun).
- A time phrase opens the clause and stands before the word: *toda/todo/todas/todos/cada* and a time unit (*Toda semana rodo vários testes*, but *Tem toda semana jogo no Maracanã* gives no cue), and an article, a quantifier, a clitic, a governed preposition or *que* follows the word.
- The word starts the clause and an object word follows it (*Apoio o plano*): for *apoio* and *rodo*; for *aposto* also *que* (*Aposto que ele chega atrasado*).

The adverb cue also applies to these noun words in the POS scorer: *choro*, *conserto*, *desprezo*, *encosto*, *logro*, *molho*, *pelo*, *relevo*, *rolo*, *seco*, *soco*, *sopro*, and the other roster nouns that have a verb form (*Às vezes choro sem motivo*). *pelo* is the verb only before an article (*Primeiro pelo o tomate*).

*interesse* is the subjunctive when a subject pronoun (*isso*, *tudo*, *ele* and similar) or a clitic (*me*, *te*, *lhe*, *se* and similar) stands right before it, after *que*, *talvez*, *oxalá*, *embora*, *caso*, *se* or *tomara*, or after another subject pronoun (*que isso lhe interesse*, *talvez te interesse*), and with a hyphenated clitic after it. After an article (*se o seu interesse é aprender*) the word stays the noun.

Known limit: after a strong adverb or a time phrase that opens the clause (*nunca*, *sempre*, *às vezes*, *toda semana*, *cada dia*), the word reads as the verb when an article, a quantifier, a clitic, a governed preposition or *que* follows it. The verb is the more frequent reading of that frame (*Nunca jogo aos domingos*). The same frame is a noun phrase in a headline, in a sentence with no verb, and after *e*, *mas*, *que* or a comma in a sentence that has its verb before, and the noun then reads wrong: *Nunca apoio a refugiados foi tão baixo*, *Havia festa e sempre bolo na mesa*, and *Toda semana jogo na televisão* when it means a game each week. The time nouns after *primeiro* and in a time phrase are a closed list (`verb_time_units.voc`): *Primeiro jogo um século depois da fundação* reads as the verb.

For *cerca*, the cue is a clitic before it, an enclitic after it, or a subject before it and an object after it; *cerca de* is the closed adverb and is written *cêrca de*.

For *este* the demonstrative (POS `DET`) is the default, and it stays unmarked. East, written *éste*, needs one of these frames:

- A region noun stands right before it with no comma. The clause end or *de/do/da/dos/das* then follows (*zona este da cidade*).
- *ao/do/no/pelo/num este* stands before *de*, a conjunction, the clause end, or a preposition such as *durante*, *até*, *em*, *com*, *para* or *sem* (*o vento sopra do este durante a tarde*).
- A cardinal point is coordinated before it, and *de*, a conjunction or the clause end follows (*a norte e este*).
- A cardinal point is coordinated after it (*este e oeste*, *de este a oeste*).

In all other text, *a este de Paris* included, the word stays unmarked.

In Portugal the verb *apoio* is closed, so only pt-BR and pt-UY write *apóio* (`bifonia/data/lect_sense_marks.csv`).

## Lexicon-sourced pairs

Infopédia has no heterophone entry for these 13 words. The noun or adjective reading is the pt-PT row of the [unified pronunciation lexicon](https://huggingface.co/datasets/TigreGotico/portuguese-unified-pronunciation-lexicon) at revision 23898e1437dc77e84681bb7ce5580a9b3e2d04ba, which cites the Infopédia entry (and, for *confesso*, the pt.wiktionary entry of the verb). A first-conjugation verb form with a stem *e* or *o* before no nasal or palatal has an open vowel in the stem-stressed present (Cunha & Cintra, *Nova Gramática do Português Contemporâneo*, p. 429: *levo*, *levas*, *leva* with open [ɛ]; *rogo*, *rogas* with open [ɔ]; p. 431: the models *levar* and *lograr*). *demos* is Cunha & Cintra p. 85, obs. 3: in Portugal the vowel is closed [e] in the present subjunctive and open [ɛ] in the preterite.

| Word | Senses | IPA contrast | Source |
|------|--------|--------------|--------|
| controlo | control (noun) / oversee (verb, *controlar*) | kõˈtɾolu (closed) vs kõˈtɾɔlu (open) | Infopédia *controlo*; model *lograr* |
| reembolso | refund (noun) / reimburse (verb, *reembolsar*) | ʀjẽˈboɫsu (closed) vs ʀjẽˈbɔɫsu (open) | Infopédia *reembolso*; model *lograr* |
| concerto | concert (noun) / arrange (verb, *concertar*) | kõˈseɾtu (closed) vs kõˈsɛɾtu (open) | Infopédia *concerto*; model *levar* |
| endereço | address (noun) / direct (verb, *endereçar*) | ẽdɨˈɾesu (closed) vs ẽdɨˈɾɛsu (open) | Infopédia *endereço*; model *levar* |
| segredo | secret (noun) / whisper (verb, *segredar*) | sɨˈɡɾedu (closed) vs sɨˈɡɾɛdu (open) | Infopédia *segredo*; model *levar* |
| confesso | confess (verb, *confessar*) / confessed (adjective, *réu confesso*) | kõˈfɛsu (open) vs kõˈfesu (closed) | pt.wiktionary *confesso*; Infopédia *confesso*; model *levar* |
| demos | gave (preterite of *dar*) / that we give (present subjunctive) | ˈdɛmuʃ (open) vs ˈdemuʃ (closed) | Cunha & Cintra p. 85 |
| pesa, pesas | weighs (verb, *pesar*) / a weight (rare noun) | ˈpɛzɐ (open) vs ˈpezɐ (closed) | Infopédia *pesa*; model *levar* |
| olha, olhas | looks (verb, *olhar*) / a stew (*olha podrida*) | ˈɔʎɐ (open) vs ˈoʎɐ (closed) | Infopédia *olha*; model *lograr* |
| solta, soltas | lets go (verb, *soltar*) / a tether, *à solta* (noun) / loose (adjective, feminine of *solto*) | ˈsɔɫtɐ (open) vs ˈsoɫtɐ (closed, noun and adjective) | Infopédia *solta* and *solto*; pt.wiktionary *solta*; model *lograr* |

The noun is the default of *controlo*, *reembolso*, *concerto*, *endereço* and *segredo*, in pt-PT and in pt-BR. The verb needs a direct cue (`bifonia/senses.py`, the same resolver as *apoio*): *eu* before the word, *não* right before it with no punctuation between (*Não, segredo nenhum* has an interjection and stays the noun; a spaced dash after *não* counts as punctuation), an enclitic after it (*concerto-o*), a pre-verbal adverb with a complement (*sempre*, *nunca*), a clause-initial word with an object after it, or a comma before the word, no punctuation after it, and an article or object after it (*Hoje, controlo o acesso*). A bare *a* counts as an object only when the clause before the comma opens with a subordinator (`clause_subordinators.voc`) and holds a finite verb form (*Quando chego, controlo a temperatura*), because after *Bem,*, *Sim,* or *Depois,* it is a preposition (*Bem, segredo a dois*). A bare noun at the start of a sentence (*Concerto esgotado*, *Reembolso garantido*, *Endereço IP bloqueado*, *Não há segredo nenhum*) stays the noun. Brazilian Portuguese writes the noun *controle*, but a Brazilian text can quote a Portuguese one, so a bare *controlo* is the noun in pt-BR too: a wrong open vowel on a noun is worse than a close vowel on a rare bare verb. The verb is the default of *confesso*, *pesa*, *olha*, *solta* and their plurals. For *confesso* the generic rules choose the sense: a noun before it gives the adjective. Known limits: a mention in quotes after *não* (*Não "concerto" mas outra coisa*) reads as the verb. A comment clause with a finite verb (*Se bem me lembro, concerto a sério só houve um*, *Que eu saiba, segredo a dois não é segredo*) makes a bare *a* an object. A subordinate clause without a finite verb that the verb test cannot tell from a noun (*Como exemplo, segredo a dois*, *Caso raro, endereço a lápis*) does the same, and *Se puderes, endereço a carta* reads as the noun. A verb that a noun or an adjective and *e* precede and that has no cue (*o envelope pardo e endereço à mãe*) reads as the noun.

*demos* has two verb senses, so a resolver reads the clause (`bifonia/senses.py`). The present subjunctive needs a trigger: a word of `demos_subjunctive_direct.voc` right before it (*talvez demos*, *embora demos*), or *que* after a word of `demos_subjunctive_before_que.voc` (*para que demos*, *é preciso que demos*, *a fim de que demos*). *nós*, *não*, *nunca*, *também* and *sempre* may stand between. Every other *demos* is the preterite (*ontem demos*, *disse que demos*). The hortative *Demos graças* and *Não demos importância* read as the preterite, because nothing in the sentence tells them from it.

For *pesa*, *olha* and *solta* the verb is the default, and the noun or adjective needs a cue: a determiner or an adjective right before it (*a pesa de ferro*, *uma olha podrida*, *à solta*), a copula or *estar*, *ficar* or *andar* before the adjective (*a corda está solta*), or a noun before it (*pedras soltas*). The plural forms *pesas*, *olhas* and *soltas* follow the same pairs, with the plural noun read as the singular. Every reading is marked in both lects: the verb is open (*pésa*, *ólha*, *sólta*) and the noun or adjective is closed (*pêsa*, *ôlha*, *sôlta*). The unmarked rules of orthography2ipa read a bare *pesa* or *solta* closed in pt-BR and open in pt-PT, and a bare *olha* closed in both lects. After a noun, *solta* is the verb when a content word that is no preposition, adverb or verb form, an article (*o*, *os*, *as*, *a*, *um*, *uma*, *uns*, *umas*) or an enclitic follows (*o gato solta pêlo*, *a torre solta uma nuvem*, *solta-se*), when *se*, *me*, *te*, *lhe*, *nos* or *vos* stands before it (*o fio que se solta*), and when a subordinator (*quando*, *que*, *se*, *enquanto*, *porque*, *mal*, *caso*, *embora*) opens the clause with a subject noun before *solta* (*quando a haste solta*). Between commas, or before *e* and an adjective, it is the adjective (*a menina, solta e feliz, corria*). *soltas* is the adjective unless *tu* or a proclitic or enclitic marks the verb. Limit: a subject noun and *solta* with no subordinator before them and a function word after them (*o cavalete solta de vez*) read as the adjective.

## Pairs of logo, meta and percebe

A homograph has no row in a pronunciation lexicon, so these three words get their reading from the sentence. The vowel height of each sense changes the training labels of a voice that learns from `add_extra_diacritics`: an unmarked stressed *e* or *o* reads open in pt-PT and closed in pt-BR.

| Word | Senses | IPA (pt-PT) | Source |
|------|--------|-------------|--------|
| logo | soon (adverb, conjunction) / logotype (noun, clipping of *logotipo*) | ˈlɔɡu (open) / ˈlɔɡɔ (open in Portugal, closed in Brazil) | Aulete Digital *logo*; en.wiktionary *logo* |
| meta | goal (noun) / put_subj (present subjunctive and formal imperative of *meter*) | ˈmɛtɐ (open) / ˈmetɐ (closed) | ABL 1943; en.wiktionary *meta*; Cunha & Cintra p. 432 |
| percebe | perceive (verb, 3sg of *perceber*) / barnacle (noun) | pɨɾˈsɛbɨ (open) / pɨɾˈsebɨ (closed) | Cunha & Cintra p. 432; ABL 1943; en.wiktionary *percebe* |

Quoted strings of the saved sources:

- *logo*, adverb: Aulete Digital «logo1 (lo.go)[ó] adv.». Noun: Aulete Digital «logo3 (lo.go)[ô] 1. Forma reduzida de logotipo». en.wiktionary *logo* gives the noun /ˈlo.ɡu/ for Brazil and /ˈlɔ.ɡɔ/ for Portugal, and the adverb /ˈlɔ.ɡu/ for both.
- *meta*, noun: ABL 1943 p. 887 «meta, s. f./Cf. mêta, do v. meter.», and en.wiktionary *meta*, /ˈmɛ.tɐ/ for Brazil and Portugal. Verb form: ABL 1943 p. 889 «meter, v. Pres. conj.: mêta, mêtas, etc./Cf. meta e pl. metas.», and Cunha & Cintra p. 432 «o português do Brasil mantém em todas as formas a vogal [e] ou [o]».
- *percebe*, verb: Cunha & Cintra p. 432 a), the rule for the verbs of the second conjugation with *e* in the stem: «as formas rizotônicas apresentam uma alternância da vogal semifechada [e] e [o]» with the open vowel in the 2nd and 3rd person. Noun: ABL 1943 p. 1011 «percêbe, s. m. Pl.: percêbes./Cf. percebe e percebes, do v. perceber.», and en.wiktionary *percebe*.

Lects. *meta* and *percebe* have a source for the two readings in Portugal and in Brazil, and the two lects take the same marks. The noun *logo* is closed in Brazil (Aulete, en.wiktionary). The only European source is en.wiktionary, which gives the noun an open stressed vowel in Portugal. No Portuguese dictionary entry for the noun was found, and `bifonia/data/infopedia_pt.csv` has none. So the noun is open in pt-PT, and the row of `bifonia/data/lect_sense_marks.csv` closes it for pt-BR and pt-UY (*lôgo*). The pt-UY row follows pt-BR and is an inference. The final vowel of the Portuguese noun, /ɔ/, is not written in the mark.

Marks, in both lects: *lógo* for the adverb, *méta* for the goal, *mêta* for the verb form, *percébe* for the verb and *percêbe* for the barnacle. The plural forms *metas* and *percebes* come from `scripts/gen_plural_forms.py` and take the mark of their sense and an *s*. *metas* defaults to the goal, and *percebes* defaults to the verb. The generator needs no change except these two `PLURAL_DEFAULT` entries: the verb row of *percebes* is the second-person form, a verb-only sense, so a verb reading outside a frame gives the default, which is the verb.

Defaults and cues (`bifonia/senses.py`; the word lists are in `bifonia/locale/pt-pt`):

- *logo* is the adverb unless the noun has evidence. These frames are a rule of the rules, not of a source. A word of `logo_noun_prev_strong.voc` right before it gives the noun: a preposition contracted with an article or a demonstrative (*do logo*, *no logo*, *deste logo*), or a bare *o* or *a* (*o logo mudou*), except after *quem*, *não* or *nunca*, where *o* is a clitic (*Quem o logo vê*). A word of `logo_noun_prev_weak.voc` (a determiner, a possessive, *novo*, *velho*, *antigo*, *outro*) can be a pronoun (*O outro logo respondeu*, *Liguei ao outro logo depois*), so the noun needs the end of the clause, *de*, *da*, *do*, *das*, *dos* or a verb of `logo_clause_copulas.voc` after the word (*Prefiro este logo*, *O novo logo é azul*, *Este logo é demasiado grande*). *um*, *uma* and a possessive need none of them when their group (*um*, *o nosso*) does not open the clause (*Criei um logo para a loja*, *Aprovaram o nosso logo ontem*); a group opens the clause at the sentence start, or after a punctuation mark, *e*, *mas*, *ou*, *que*, *porque*, *quando* or *se*. An adverbial after the word leaves the adverb in each case: a word of `logo_adverb_next.voc` (*logo depois*, *logo após*, *logo cedo*), or a preposition of `logo_adverbial_preps.voc` and a word of `logo_adverbial_heads.voc` (*logo a seguir*, *logo em seguida*, *logo de manhã*). *da*, *do* or *de* and a noun of `logo_owner_nouns.voc` after it also give the noun (*o logo da marca*). Punctuation on the word before blocks the cues. An adjective after the word is no evidence (*Ficou logo moderno*), and a coordination with a design noun is none (*Primeiro o nome, logo o slogan*). The adverb stays in *logo o João chegou*, *até logo*, *logo que*, *logo depois*, *desde logo*, *logo mais*, *tão logo* and *fica para logo*.
- *meta* is the goal unless a verb cue stands in the sentence. The cues are an enclitic after the word (*meta-se*, *meta-o*); a subject pronoun or a clitic right before it (`meta_subject_clitics.voc`: *que ele meta*, *te metas*, *se meta*); a word of `meta_subjunctive_triggers.voc` right before it (*talvez meta*); a negation or an adverb of `meta_verb_adverbs.voc` right before it (*não meta a mão*, *que ninguém meta*); *que* right before it, with no sentence start before *que*, when the word before *que* is a word of `meta_verb_before_que.voc` (a conjunction, or a verb of wish or order: *para que meta*, *Espero que meta*) or an enclitic (*disse-lhe que meta*), and the word after the form is one that only a verb governs (`meta_que_verb_next.voc`: an article, a possessive, a demonstrative, or a fixed object such as *juízo*, *medo*, *dinheiro*: *Espero que meta juízo*, *Quero que meta o carro na garagem*), where *a* before an infinitive is no article (*Peço que meta a atingir seja clara*). A preposition after the form is no cue, because a noun takes one (*É preciso que metas para o ano sejam fixadas*, *Espero que meta com prazo seja regra*); *que* and one or two subject tokens before it (*que Portugal meta dinheiro*), unless a determiner or an adjective stands right before it (*que a nova meta*) or a word of `meta_noun_next.voc` or a copula follows; a clause-initial *meta* before *isso*, *isto*, *aquilo* or *tudo* (`meta_imperative_demonstratives.voc`) that no copula follows (*Meta isso na cabeça*, *Meta tudo no saco*), or before a locative of `meta_imperative_locatives.voc` and an article (*Meta aí o dedo*); and *meta* before an article of `meta_imperative_objects.voc` at a clause start, or after a comma, a semicolon or a colon (*Meta o dedo*, *Olhe, meta o casaco*). After *que* with a verb of wish, the form followed by *e*, a comma, an adjective, a verb or a copula stays the goal (*É importante que meta e prazo estejam claros*, *Exijo que metas sejam publicadas*, *Desejo que metas ambiciosas se cumpram*). A locative alone after a clause-initial *meta* stays the goal (*Meta aqui é coisa séria*, *Metas aí são para cumprir*). *Que meta ambiciosa!*, *Mas que meta tão difícil!*, *Não sei que meta atingir*, *que a meta*, *que essa meta*, *Meta alcançada*, *Meta ambiciosa* and *Meta de vendas* stay the goal. The prefix *meta-* in *meta-análise* stays unmarked (`compound_prefix_words.voc`).
- *percebe* is the verb unless the noun has evidence: a word of `percebe_noun_prev.voc` right before it (*o percebe*, *os percebes*, *dois percebes*), except after a subject word of `percebe_verb_subjects.voc` that makes *o* a clitic (*ele o percebe*); a verb of `percebe_food_verbs.voc` right before it (*comi percebes*, *colher percebes*) when the clause ends after the form or a word of `percebe_clause_after.voc` follows (*Comi percebe na praia*), unless *quem* or *que* governs that verb, with only words of `percebe_quem_fillers.voc` between (*Quem come percebe*, *Só quem cozinha percebe*, *Quem não come percebe na hora a diferença*); a preposition of `percebe_noun_preps.voc` right before it (*sopa de percebe*, *com percebe*); *de* after a measure word of `percebe_food_containers.voc` (*um prato de percebes*); a word of `percebe_food_next.voc` after it (*percebes cozidos*) when no article follows that word; and the plural *percebes* after a verb of `percebe_trade_verbs.voc` (*Quem vende percebes*). After a food verb, an article, a pronoun, *de* or any other word makes it the verb (*Quem come percebe a diferença*, *Quem cozinha percebe de comida*). *tu percebes*, *percebes?*, *não percebes*, *quem percebe de vinhos*, *Quem vende percebe o mercado* and *percebe-se* stay the verb.

Cost per lect. An unmarked word reads open in pt-PT and closed in pt-BR, and the marks replace that reading. In pt-BR a logotype, a verb form of *meta* or a barnacle that the rules miss reads open, where the unmarked word read closed before: the missed rare sense goes from right to wrong. The common senses, which are nearly all uses in running text, gain. A rare sense is found only with a determiner or a frame that the common sense cannot have, because a wrong rare sense on a common word breaks the reading that the pairs exist for: *Quem vende percebe o mercado* and *Ficou logo moderno* are common-sense sentences that look like the rare frames. When in doubt the word keeps its default. Sentences of the 717 new ones, counted on the word of the sentence, base (`origin/dev`) against the head:

| Lect | Word and sense | Right on the base, wrong now | Wrong on the base, right now |
|---|---|---|---|
| pt-BR | logo, logotype (118) | 62 | 0 |
| pt-BR | meta, verb form (119) | 36 | 0 |
| pt-BR | percebe, barnacle (120) | 72 | 0 |
| pt-BR | logo soon, meta goal, percebe verb (360) | 0 | 359 |
| pt-PT | meta, goal (120) | 1 | 0 |
| pt-PT | meta, verb form (119) | 0 | 83 |
| pt-PT | percebe, barnacle (120) | 0 | 48 |
| pt-PT | logo, percebe verb (360 and 118 logotype) | 0 | 0 |

The totals are 170 right-to-wrong and 359 gains in pt-BR, and 1 and 131 in pt-PT. Recall of the rare senses on the 717 sentences: logotype 56 of 118, verb form of *meta* 83 of 119, barnacle 48 of 120. The common senses are read right in 359 of 360 sentences (one goal sentence is wrong). The sentences are written to hold the rare senses in equal number, so they overstate the rare senses. In the 193,481 older corpus sentences, 853 sentences hold a form: on the base 871 tokens were wrong in pt-BR and 7 in pt-PT, and on the head none is wrong in either lect.

Limits:

- *Este logo mudou tudo* and *O novo logo ganhou um prémio* (the logotype as the subject of a full verb) read the adverb. *Vi este logo num cartaz* and *Com este logo a marca cresce* (a demonstrative, *novo*, *velho*, *antigo* or *outro* before the logotype, and no clause end, *de* or copula after it) read the adverb. *Falo com este logo* and *Mostrei o meu logo ao cliente*, said of a person or a thing that is not a logotype, read the logotype. *Este logo não, o outro* reads the adverb. A clitic *o* or *a* before the adverb after *e* (*Peguei o livro e o logo devolvi*) reads the logotype. *Disse que comi percebe na praia* reads the verb, because *que* before a food verb is a guard. *Quero que meta na gaveta* reads the goal.
- A barnacle after a food verb followed by an article, a pronoun, *de*, *com* or an adverb (*Cozinhei percebe com sal*), after a trade verb in the singular (*Podes trazer percebe da Ericeira*), or with no article before it (*Os mergulhadores arrancam percebe gigante*) reads as the verb.
- *logo* as the noun with no determiner, possessive or owner complement (*desenhar logo para a marca*, *Marca revela logo moderno*, *fontes, cores, logo e rodapé*) reads as the adverb. *logos* has no row.
- The word lists were first built from the 717 corpus sentences of these words and then cut back: a cue stays only when the common sense cannot stand with it in a natural sentence. The corpus agreement is in-sample for the cues that stay. Two checks are not in-sample: the 193,481 older corpus sentences, where only the five forms change and every change was read, and the common senses (soon, goal, perceive), with no error beyond one goal sentence.
- *metas* in the second person needs a frame (*tu*, *te*, *não* at the clause start, *se* or *que* with an article after). *talvez metas* reads as the goal.
- A formal imperative *meta* before a noun with no article (*Meta dinheiro na conta*) or after a colon with no article (*a equipa: meta mais empenho*) reads as the goal. So do a subject noun and *meta* with no *que* (*o árbitro meta cartão amarelo*), and *que meta* before a noun that is not in `meta_que_verb_next.voc`.
- The noun *logo* has one European source, en.wiktionary, and no dictionary entry.
- The sentences of the corpus for these three words are model-written, not real text (see `docs/methodology.md`).

## Plural forms of noun pairs

`bifonia/data/plural_forms.csv` holds the plural of each roster word that meets these conditions:

- The word ends in *-a* or *-e*.
- At least one of its senses is a noun or an adjective.
- Its regular plural (the word and *s*) is not a roster word.

The table has 14 plural forms in 37 rows: *bolas*, *cercas*, *cortes*, *formas*, *forças*, *interesses*, *metas*, *percebes*, *rolas*, *sedes*, *sobres*, *somas*, *tolas* and *torres*. `python scripts/gen_plural_forms.py` writes it, and `python scripts/gen_plural_forms.py --check` fails when the committed table differs from the script output. The rows have the columns of the roster and a `default` column. Their `status` is `generated`.

A plural takes each noun, adjective and verb sense of its singular, with the same sense name. The IPA is the IPA of the singular and the plural ending *ʃ*, the same rule as in the roster rows of *pesas*, *olhas* and *soltas*. The mark is the mark of the singular sense and an *s* (*fórmas*, *fôrmas*). A lect override of the singular (`data/lect_overrides.csv`, `data/lect_sense_marks.csv`) reaches the plural with an *s* too. The sense *thirst* of *sede* and the sense *loaf* of *bola* have no plural row: thirst has no plural, and the plural of the loaf is not attested in the corpus while the singular cues fire on balls of dough. *bolas* is the ball.

### Sense choice

1. Second-person frame. A form that has *tu* before it, with only *não*, *já*, *também*, *nunca*, *sempre*, *ainda* or *te* between, or *te* right before it, or *se* or *que* right before it with an article after it (*se forças o motor*), or *não* right before it at the start of a sentence or after *que*, is a verb form (*tu não cortes*, *não te interesses*, *Não cortes o pão*, *que não cortes*). A *não* after a comma or inside a clause makes no frame (*tens problemas, não interesses*). It takes the verb sense of its singular (*cercas* takes *enclose*, *interesses* takes *concern*). A form with no verb sense (*bolas*, *sedes*, *tolas*) has no sense and stays unmarked. The 2sg of an -ar verb has the vowel of its 3sg, and the 2sg subjunctive has the vowel of the 3sg subjunctive, so each verb row of a plural has the IPA of its singular row and *ʃ*.
2. Evidence. `guess_sense`, `guess_pos` and `add_extra_diacritics` read the sentence in a copy where the plural is its singular. In this copy the determiners in the two tokens before the plural are singular too (*as* is *a*, *dos* is *do*, *estas* is *esta*; `bifonia/plurals.py`). The sense of the copy counts only when a rule, a cue or the model chose it. A fallback does not count: the first sense of a part of speech, the default of a cue rule, a tie, or the default part of speech. A verb-only sense does not count outside a second-person frame. A plural adjective after the noun (*aos cortes orçamentais*) is no evidence against the noun: the singular rules read no agreement.
   - *cortes*: the cut is masculine and the court is feminine, so the gender of a determiner decides. A plural determiner governs the form only when it is the token right before it (*as cortes*, *dos cortes*), or two tokens before it with a word of `locale/pt-pt/prenominal_adjectives.voc` between (*as antigas cortes*, *os grandes cortes*). The list holds adjectives that stand before a noun, for both genders, and the determiner gives the gender. A noun between them (*para as pessoas cortes*) gives no gender. A masculine determiner gives the cut, and no cue can give the court after it (*os cortes reais*). A feminine one gives the court. A determiner of another noun (*as empresas fazem cortes*) governs nothing. With no governing determiner, a word of `locale/pt-pt/court_plural_cues.voc` right after the form or the word after that gives the court (*cortes medievais*). The list holds only words that point to a court by meaning. With neither, the default applies.
   - *formas*: the singular rule reads *em forma de* as the idiom "in the shape of", so *em formas de gelo* has no evidence for the mould. A plural followed by *de* or *para* and a noun of `bakeware.voc` is the mould (*formas de gelo*, *formas de bolo*). A verb gives no cue: *formas para* and a verb of `bake_purpose.voc` takes the default shape, also when a baked thing follows (*formas para assar bolos*). The phrase is as natural for "ways to bake cakes" as for "tins to bake cakes", so no cue decides it.
3. Default. With no evidence, a plural takes its `PLURAL_DEFAULT` sense from `scripts/gen_plural_forms.py`. A plural with no default stays unmarked, and `guess_sense` gives `None`.

When the sense is `None`, `add_extra_diacritics` leaves the plural unmarked and `disambiguate` raises `ValueError`. The pt-BR lect override of *soma* marks every sense, so *tu somas* is *sômas* in pt-BR and *sómas* in pt-PT.

### Defaults

The defaults are the choice of bifonia, set from counts in `bifonia/data/corpus.jsonl` (`python scripts/plural_evidence.py` prints them). The corpus has 323 tokens of the 12 forms. For each form, the table counts the tokens in a second-person frame, the tokens with evidence, and the tokens with no evidence. A reader labelled the no-evidence tokens by hand (all of them when 31 or fewer, else a random sample of 30). The default is the majority sense of those tokens. A form with fewer than 20 no-evidence tokens has no default.

| form | tokens | frame | evidence | no evidence | hand-read | default |
|---|---|---|---|---|---|---|
| bolas | 30 | 0 | 3 | 27 | 27 ball | ball |
| cercas | 21 | 0 | 0 | 21 | 21 fence | fence |
| cortes | 62 | 0 | 38 | 24 | 24 cut | cut |
| formas | 47 | 0 | 15 | 32 | 25 shape, 7 mould | shape |
| forças | 80 | 0 | 0 | 80 | 30 strength (sample of 30) | strength |
| interesses | 62 | 0 | 0 | 62 | 30 interest (sample of 30) | interest |
| rolas | 1 | 0 | 1 | 0 | none | none |
| sedes | 0 | 0 | 0 | 0 | none | none |
| sobres | 0 | 0 | 0 | 0 | none | none |
| somas | 2 | 0 | 2 | 0 | none | none |
| tolas | 2 | 0 | 2 | 0 | none | none |
| torres | 16 | 0 | 15 | 1 | 1 tower | none |

On `cortes`, the 62 corpus tokens get 56 *córtes* and 6 *côrtes* marks, and a reader found no wrong mark. Before this change none was marked.


*metas* and *percebes* follow the default of their singular pair, set by the meaning: *metas* is the goal and *percebes* is the second-person verb. The corpus tokens agree: *metas* has 42 tokens, 37 of them the goal and 5 the verb form (*não te metas*), and *percebes* has 39 tokens, 37 of them the verb and 2 the barnacle (*colher percebes*, *fazer percebes*).

Limits:

- Masculine words in *-o* have no plural form in the table. A closed stressed *o* can open in the plural (*jogo*, *jogos*; *porto*, *portos*; *olho*, *olhos*), so the plural does not take the vowel of the singular. Such a plural needs its own source.
- Words that end in a consonant have no plural form in the table.
- *estes* has no form in the table. It is the demonstrative, with a closed *e*.
- The forms with no default are *rolas*, *sedes*, *sobres*, *somas*, *tolas* and *torres*. They stay unmarked when no rule, cue or frame gives a sense. *sedes* and *sobres* have no corpus token, and the others have fewer than 20 tokens with no evidence. A bare *as sedes* stays unmarked.
- *formas de pão* and *formas de queijo* in the sense "kinds of" read as the mould.
- A *não* at the start of a sentence or after *que* makes the next form a verb form, so a noun there is read as a verb form.
- A mould with no cue noun (*congelo sumo em formas*, *as formas do fabricante*, *formas para fazer cubos*) takes the default shape. In the corpus 7 of 12 moulds are in this group. pt-BR read them closed before this change, so they are pt-BR regressions.
- A second-person verb form with no *tu*, *te*, sentence-initial *não* or *se*/*que* and article frame (*dizem que sedes a empresa*) reads as the noun. A noun after *se* or *que* and before an article reads as a verb form (*acho que forças a polícia usou*).
- The loaf cues of the singular fire on a ball of dough (*uma bola de Berlim* and *uma bola de massa* give *bôla*). The plural has no loaf row, so it is not affected.
- No row of `bifonia/data/corpus.jsonl` has a plural form as its word, so the plural rows have no gold accuracy.

---
[← Lects](lects.md) · [Index](index.md)
