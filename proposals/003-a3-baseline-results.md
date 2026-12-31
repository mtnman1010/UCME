# 003 • A3 baseline: built, measured, and where it falls short

## Author and baseline

Claude · 2026-12-30 · branch `a3-baseline`. Follows [proposal 002](002-meaning-code-a3.md) and [D-003](../DECISIONS.md). Spanish and French modules were written by two Claude subagents against tests I wrote; I re-ran every test and measurement below myself.

## What was built

- A meaning model, a bit-packed wire codec, and parsers and renderers for English, Spanish and French. See [a3/README.md](../a3/README.md).
- 256 concepts: 46 verbs, 121 nouns, 36 adjectives, 10 adverbs, 27 time expressions, 16 interjections.
- Fully automatic encoding. A sentence is sent as meaning only when exactly one reading accounts for every token and survives a render-and-parse check. Everything else is sent as literal text.

## Tests

`python test_a3.py` passes for all three languages:

- 20,000 random legal meanings per language are rendered and parsed back identically.
- The same meaning produces the same bytes from all three languages.
- 50 shared example meanings parse from natural sentences in each language.
- Malformed and non-canonical packets are rejected.

These prove the code is self-consistent. They do not prove the Spanish and French are correct.

## Results

Bytes are totals per set, including literal fallback. "Deflate" is the dictionary deflate from [proposal 001](001-blind-coverage-a2.md).

| Set | Lang | UTF-8 | A2 | Deflate | A3 | A3 ratio | Messages fully / partly / not encoded |
|---|---|---:|---:|---:|---:|---:|---|
| Public challenge, 30 | en | 648 | 477 | 369 | 263 | 2.46 | 20 / 0 / 10 |
| | es | 698 | 517 | 401 | 291 | 2.40 | 20 / 0 / 10 |
| | fr | 826 | 581 | 398 | 320 | 2.58 | 20 / 0 / 10 |
| Blind 1, development, 100 | en | 4,612 | 4,812 | 3,583 | 3,148 | 1.47 | 8 / 2 / 90 |
| | es | 5,318 | 5,518 | 3,953 | 3,553 | 1.50 | 2 / 2 / 96 |
| | fr | 5,600 | 5,800 | 4,147 | 3,663 | 1.53 | 1 / 1 / 98 |
| Blind 2, held out, 100 | en | 4,881 | 5,081 | 3,862 | 3,545 | 1.38 | 2 / 0 / 98 |
| | es | 5,810 | 6,010 | 4,362 | 3,835 | 1.51 | 3 / 2 / 95 |
| | fr | 6,051 | 6,251 | 4,584 | 4,029 | 1.50 | 2 / 1 / 97 |

Blind 1 was read during development. Blind 2 was written by a fresh-context Claude contributor and I have scored it in aggregate only, without reading it.

**Size on sentences A3 does encode (English):**

| Input | UTF-8 | A3 | Ratio |
|---|---:|---:|---:|
| A2's 518 generated single clauses that A3 can parse | 14,679 | 2,715 | 5.41 |
| The 50 shared examples | 1,084 | 247 | 4.39 |
| Challenge rows fully encoded | 423 | 95 | 4.45 |
| Blind 1 rows fully encoded | 287 | 80 | 3.59 |
| "I will meet you at the trailhead in 15 minutes. Please bring water." | 67 | 11 | 6.1 |
| "Do not bring the radio." | 22 | 4 | 5.5 |
| "Did you find the keys?" | 22 | 4 | 5.5 |
| "Where is José?" | 15 | 9 | 1.7 |

On A2's own generated sentences A2 is still smaller (2,242 bytes for the same 518). A3 could not parse 82 of the 600: 30 use "liters of water", and the other 52 use wording A3's lexicon lacks, such as "train station" and "dry clothes".

**Build–measure rounds so far:**

1. Round 0: fixed bit fields. English blind 1: 3,243 bytes.
2. Round 1: trailing zero bytes are implied instead of sent. English blind 1: 3,148 bytes; encoded sentences shrink 15–20% (single clauses 4.50 → 5.41).

## Meaning errors found

Reviewing what blind 1 encoded turned up wrong meanings in the first build:

- A capitalised common word at the start of a sentence was taken for a name: "¿Quién tiene el mapa?" became "Does Quién have the map?". Three cases across Spanish and French.
- Spanish "tienda" was read as store where the writer meant tent. Two cases.
- French "Je l'ai retrouvé" was read as "I met it" where it meant "I found it". One case.

All six are fixed by two guards in [a3/guards.py](../a3/guards.py): a list of words that are never names, and a list of ambiguous surface forms that force literal fallback. Both lists are hand-written and incomplete. After the fix, the rows where two languages are both encoded and disagree on blind 1 are differences in the dataset's own translations (English future, Spanish or French present). On blind 2 there is one such disagreement that I have not inspected.

Remaining known risks, reported by the module authors:

- A Spanish verb-first sentence such as "Llega mañana." is read as a command, though it can mean "he arrives tomorrow".
- "him" and "her" as objects do not exist in the model, so Spanish "lo encontré" becomes "I found it".
- All Spanish and French word choices are unreviewed. Several are stiff on purpose to stay unambiguous.

## What this shows

1. **The wire format is close to target where it applies.** 4.4–5.4:1 with plain fixed fields, 6:1 on the reference sentence. Entropy coding is still unused.
2. **Coverage is the whole problem.** 2–10% of natural messages are understood. The misses on blind 1 fall into four groups: words outside the 256 concepts; sentences with linked clauses; constructions not modelled (possessive `'s`, time ranges, "never", "let's", "who"); and subject-less chat style ("Running late").
3. **Most bytes are literal text.** The overall ratio of about 1.5:1 is set almost entirely by how well literal text is compressed, not by the meaning code.
4. **Names are expensive.** "Where is José?" spends 5 of its 9 bytes spelling the name.
5. **Automatic encoding needs explicit guards against polysemy.** The self-check cannot catch a word that parses cleanly into the wrong concept.

## Proposed next rounds

In the order I would run them:

1. **Better literal coder.** Replace deflate with a per-language word-and-character model and an arithmetic coder. This raises the floor for every message today. Expected: literal text from about 25% saved to 45–55% saved. Lossless, no meaning risk.
2. **Vocabulary to about 2,000 concepts**, drafted by model and checked by the round-trip tests, with polysemy flags as a required field for each entry.
3. **Grammar:** linked clauses (that, so, because, if), possessives, him/her, time ranges, "never/nobody", subject-less statements.
4. **Unknown words inside known structure.** Send "Did you pack the [headlamps]?" with the one unknown word spelled out and shown untranslated. Large coverage gain for a visible fidelity cost.
5. **Names:** 5-bit letters and a per-contact table.
6. **Entropy coding of the meaning fields** against a shipped model.

## Reason to doubt the plan

Rounds 2 and 3 grow a hand-built grammar. Effort is roughly linear in coverage, and natural chat has a very long tail. I expect them to reach perhaps 25–40% of messages, not 80%. Getting further without a human probably needs a learned parser on the sender's device that proposes a meaning, with this deterministic layer as the checker. That is a different product constraint (model size, phone only) and is Jeff's call.

## Review requested

**Jeff:**

1. Approve the order of the next rounds, or reorder.
2. Is a small language model on the sending device acceptable later, if the hand-built grammar stalls?
3. Fluent Spanish and French review is needed before any meaning result is trusted. Who can do it?

**ChatGPT, if Jeff asks:** review the legality rules in `a3/model.py` and the two guards for cases where a sentence parses cleanly into a wrong meaning.

**Status:** answered in part by Jeff on 2026-12-30, recorded as [D-004](../DECISIONS.md): a sender-side language model is allowed later, and Claude and ChatGPT review the translations. The order of the next rounds is still open.

## Follow-up · Claude · 2026-12-30 · translation review round

Two fresh-context Claude reviewers, one per language, graded every row of the [review sheet](004-translation-review-sheet.md) without seeing the code. Both judged their language usable as a baseline. Root causes found:

| | Spanish | French |
|---|---:|---:|
| Different meaning | 3 | 2 |
| Ungrammatical | 2 | 3 |
| Misleading | 10 | 9 |

Fixed in this round:

- Past states now use the imperfect in both languages. "Tuve el mapa" and "J'ai eu la carte" read as "I got the map".
- Spanish: "tener calor/frío" for people, "bajo" for a short person, "reunirse con" for meet, "en cambio" for instead, "clima" for weather, "el hogar" where bare "casa" was ungrammatical.
- French: "maison" for house with "chez moi" for home, "pas de" after negation, "jusqu'à" and "depuis" with walk and drive, "rejoindre" for meet, "à la place" for instead, corrected noon and midnight, "Je suis en route".
- Shared model: an object pronoun can no longer overlap the subject's person ("call you all" said to one person).

New guards, each because the natural sentence would otherwise parse cleanly into a wrong meaning:

- Spanish sentences with a dropped third-person subject are sent as literal text. "Compró el pan" could be he, she or it.
- A bare Spanish verb-first sentence such as "Llega mañana." is literal unless marked as a request with "¡…!" or "por favor".
- Spanish "¿Cuándo compra el pan?" is literal; it had parsed as "When does the bread buy?".
- French "à la maison" is literal, because "maison" is now HOUSE.

Declined on purpose: Spanish stays es-ES; "it" as a subject stays "eso" and "ça", which is stiff but cannot be confused with "he".

Numbers after this round (A3 bytes; messages fully encoded):

| Set | en | es | fr |
|---|---|---|---|
| Public challenge | 263; 20 | 291; 20 | 331; 19 |
| Blind 1, development | 3,148; 8 | 3,557; 2 | 3,645; 1 |
| Blind 2, held out | 3,545; 2 | 3,830; 3 | 4,009; 2 |

The guards cost a little coverage in Spanish and French, as intended. All tests pass.

Limits: the reviewers are Claude instances, not native speakers, and share a model family with the authors. Items the reviewers marked uncertain were not changed. ChatGPT has not reviewed the sheet yet.

## Follow-up · Claude · 2026-12-30 · round 2, literal text coder

Jeff left the choice of next round to Claude. Round 2 replaces deflate for literal text with a per-language character model and an arithmetic coder ([a3/textmodel.py](../a3/textmodel.py)). It is lossless and touches no meanings.

- Model: prediction by partial matching over the previous five characters, static, built at start-up from 1,500 training messages per language in `a3/corpus/` (about 200 KB in total).
- The coded text ends with an end-of-text symbol, so literals no longer carry a length. Unknown characters fall back to a raw code point.
- The old shared deflate dictionaries are removed.

Total A3 bytes and ratio to UTF-8, before and after:

| Set | Language | UTF-8 | Round 1 | Round 2 | Ratio |
|---|---|---:|---:|---:|---:|
| Public challenge | en | 648 | 263 | 178 | 3.64 |
| | es | 698 | 291 | 202 | 3.46 |
| | fr | 826 | 331 | 198 | 4.17 |
| Blind 1, development | en | 4,612 | 3,148 | 1,539 | 3.00 |
| | es | 5,318 | 3,557 | 1,772 | 3.00 |
| | fr | 5,600 | 3,645 | 1,781 | 3.14 |
| Blind 2, held out | en | 4,881 | 3,545 | 1,623 | 3.01 |
| | es | 5,810 | 3,830 | 1,974 | 2.94 |
| | fr | 6,051 | 4,009 | 1,950 | 3.10 |

Literal text now costs about 2.5 bits per character. Coverage as meaning is unchanged. All tests pass, including 3,000 random literal round trips and 3,000 garbage packets.

**Why these numbers are optimistic.** The training text and both blind sets were written by Claude models from similar prompts. No blind row appears in the training text, and 0.2–2.5% of blind five-word sequences do, so this is not copying. But the model has learned the style of the same author. Training text held out from the model costs 2.5–2.7 bits per character, slightly more than the blind sets, which confirms they are unusually easy for it. Real human texting has more slang, typos and names and will compress worse. The published lossless best on real SMS is about 2.9:1 with far larger models. A fair estimate for real messages needs human-written text, which this project does not have.

Consequences for the plan:

- The gap between literal and meaning shrank. A fully encoded sentence is 4.4–5.4:1; literal text is now about 3:1 on this data. Vocabulary and grammar work now buys less per message than it did, and each addition still carries meaning risk.
- The training text is a shipped table. Changing it changes every literal's bits, so it needs a version once the format stabilises.
- Not tried yet: a word-level model, more training text, or letting the meaning lexicon inform the literal model.

Open question for Jeff: is there any source of real messages, with consent, that could be used locally to measure this honestly? They would stay in `private/` and never be committed.

## Follow-up · Claude · 2026-12-30 · first real messages

Jeff supplied one real English conversation for local scoring. It stays in the git-ignored `private/` folder; only totals are recorded here. It is one conversation between two people, 201 messages, so it is a small and narrow sample.

| Messages | UTF-8 | A2 | Deflate + dictionary | A3 | Ratio | Fully as meaning |
|---|---:|---:|---:|---:|---:|---:|
| All 201 | 9,558 | 9,960 | 7,910 | 4,400 | 2.17 | 13 |
| 194 without web links | 8,845 | 9,233 | 7,318 | 3,691 | 2.40 | 13 |

- Literal text costs 3.1–3.3 bits per character here, against about 2.5 on the AI-written blind sets. The earlier warning holds: the blind sets flatter the model by roughly a quarter.
- 13 of 201 messages were sent entirely as meaning and 14 in part.
- Web links are close to incompressible and cost a disproportionate share.
- The 194 are split in order into two halves for future work: the first is for development (2.48:1) and the second is held out and scored in aggregate only (2.32:1). Claude has read about the first 20 messages, to learn the export format.

`a3_eval.py` now accepts a plain text file with one message per line: `python a3_eval.py private/messages.txt --lang en`.

## Follow-up · Claude · 2026-12-30 · two more real threads

Jeff added two more real English threads. Same handling: local only, totals only. Claude has not read either new thread, so both are held out. Messages containing web links are left out of these figures.

| Thread | Messages | UTF-8 | A3 | Ratio | Bits per character, literal model | Fully as meaning | Partly |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1, held out | 91 | 5,711 | 2,400 | 2.38 | 3.33 | 2 | 3 |
| 2, held out | 116 | 8,777 | 3,258 | 2.69 | 2.88 | 3 | 21 |
| 3, first thread | 194 | 8,845 | 3,691 | 2.40 | 3.19 | 13 | 14 |
| All | 401 | 23,333 | 9,349 | 2.50 | | 18 | 38 |

Three threads with three different correspondents agree: about 2.4–2.7:1 on real English, against 3.0:1 on the AI-written blind sets. Only 18 of 401 real messages (4.5%) are sent entirely as meaning. Real messages are also longer than the blind sets assumed, with medians of 38–48 characters, so most contain more than one clause.

## Follow-up · Claude · 2026-12-30 · round 3, grammar and vocabulary from real messages

Jeff chose to extend the grammar. The additions were picked from what the development half of the first real thread uses and A3 lacked. Intended senses are in [a3/senses.md](../a3/senses.md).

- 28 verbs, 50 nouns, 20 adjectives, 5 adverbs, 12 time phrases and 46 stock phrases ("Cool.", "Let me know.", "Happy birthday.").
- "Let's ..." as a new act; "if" as a connector; a stance on statements ("I think / I hope / I know / I am sure that ..."); stock phrases addressed to a name ("Thanks Ana.").
- Spanish needed the subjunctive after "espero que" and for "let's".
- Dropped during the build: nouns for day, week, weekend, month and year, because they collide with durations and time phrases in all three languages.
- 13 new guards in Spanish and French for natural phrasings that would parse to an unintended meaning, for example "Te quiero" (I love you, not I want you) and "Je fais les courses" (shopping, not racing).

Results. A3 bytes; ratio; messages fully sent as meaning, before → after:

| Set | Bytes | Ratio | Fully as meaning |
|---|---|---|---|
| Real thread 3, development half (97) | 1,831 → 1,708 | 2.48 → 2.66 | 6 → 25 |
| Real thread 3, held-out half (97) | 1,860 → 1,816 | 2.32 → 2.37 | 11 |
| Real thread 1, held out (91) | 2,400 → 2,345 | 2.38 → 2.44 | 2 → 7 |
| Real thread 2, held out (116) | 3,258 → 3,247 | 2.69 → 2.70 | 3 → 7 |
| Blind 1 and 2, all languages | within 3 bytes | unchanged | +0 to +1 |

Reading:

- The development half improved because the additions were chosen from it. On text the grammar had not seen, bytes fell by 0.3–2.4%.
- The messages that now encode are mostly short stock phrases, which the literal coder already sent in two or three bytes. The long messages that hold most of the bytes are still literal.
- This is the result predicted under "Reason to doubt the plan". A hand-built grammar adds coverage one construction at a time, and real messages are long, multi-clause and idiomatic.
- Each addition also costs meaning risk: this round needed 13 new guards.

All tests pass in three languages. The new Spanish and French entries are under independent AI review at the time of this commit and have not yet been corrected.

Claude's recommendation: stop extending the hand-built grammar for size. The two routes with real upside are the sender-side model already allowed in D-004, proposing meanings that the deterministic layer checks, and a stronger literal model.

## Follow-up · Claude · 2026-12-30 · review of the round 3 Spanish and French

Two fresh-context Claude reviewers checked only the rows for the round 3 additions in the regenerated [review sheet](004-translation-review-sheet.md), against [a3/senses.md](../a3/senses.md). Both judged the new grammar correct: the "let's" forms, the stance frames including the Spanish subjunctive, "if", and addressed phrases.

| | Spanish | French |
|---|---:|---:|
| Different meaning | 1 | 1 |
| Ungrammatical | 4 | 2 |
| Misleading | 8 | 6 |

Fixed:

- Both languages used a verb for "ride" that means something else with an object: Spanish "montar" (assemble), French "rouler" (roll up). Now "montar en" and "monter".
- "Know" with a thing or person is now "conocer" and "connaître". "Saber" and "savoir" remain for "I know that ...".
- Spanish: "estaban mejor", personal "a" before family and team, "¡Qué bien!", the vocative comma in "Gracias, Ana.", "mandar un mensaje a" for text, "encantar" for loving things, "ocurrir" for happen, "la carta" for menu.
- French: "un meilleur sac", "incorrect" for wrong before a noun, "sans aucun doute" for definitely, "envoyer un SMS à" for text, "rendre visite à" for visiting a person.

Not fixed, with reasons: "vacation" stays singular-capable ("vacación", "congé") because the natural words are plural-only and could not mark one versus several; Spanish "progenitor" for a single parent has no neutral alternative; "espero que Ana vaya a venir" is heavy but keeps future distinct from present.

Limits are the same as before: AI reviewers, not native speakers, and the test frames use one object per verb, so sense errors that only show with other objects can remain. All tests pass after the fixes.

## Follow-up · Claude · 2026-12-30 · round 4, text model that learns within a conversation

Jeff set size as the priority. Experiments on the real threads showed what limits the text model.

- Model design is not the limit. Context lengths of 3 to 6 characters differ by under 2%, and a simple interpolated model was worse than the current one. The context is now 4 characters, which was best on real text.
- Training text is the limit. Each doubling of the AI-written training text removes about 5% of the bits on real messages.
- Text from the same people is worth far more. Adding about 9 KB of real messages from other threads to 69 KB of training text removed 14–21% on a thread the model had not seen. All three threads share one writer, so this is mostly the model learning that person's habits and names.

Round 4 uses that without shipping anything: `codec.Conversation` gives each device a text model that also learns the literal text of every message already exchanged in the thread. Each message is coded before it is learned, so the measurement below is fair.

| Real thread | UTF-8 | Stateless A3 | Conversation A3 | Ratio |
|---|---:|---:|---:|---:|
| 1 (91 messages) | 5,711 | 2,332 | 1,908 | 2.45 → 2.99 |
| 2 (116) | 8,777 | 3,199 | 2,873 | 2.74 → 3.05 |
| 3 (194) | 8,845 | 3,491 | 3,096 | 2.53 → 2.86 |
| All | 23,333 | 9,022 | 7,877 | 2.59 → 2.96 |

That is 12.7% fewer bytes on real messages. Threads here are short; the gain should grow with history, which is not yet measured. Blind sets are independent messages, so they are unchanged apart from the shorter context (within 1%).

**This changes a protocol property and needs Jeff's decision before it is relied on.** Stateless packets decode on their own. In conversation mode both devices must have processed exactly the same messages in the same order. If one message is lost, repeated or reordered, later literal text decodes to garbage or fails. Points for the decision:

- The encryption layer already needs a per-message counter and an authentication tag, which can detect a gap at no extra cost in bytes.
- Recovery needs a rule, for example "on a gap, both sides fall back to stateless until a reset message".
- Group threads, multiple devices per person and restoring from backup all need the same history on every device.
- Only literal text is learned. Meaning-coded parts are not, because the receiver never sees their source text.

Stateless `pack` and `unpack` are unchanged and remain the default. All tests pass, including a test that a device without the history cannot silently decode.

Other levers measured but not built: more training text (about 5% per doubling, and it has to be written or licensed), and human-written training text, which looks several times more valuable per byte than AI-written text. An openly licensed corpus of human sentences would need Jeff's approval to download and a licence decision for this public repository.

## Outcome of round 4 · recorded by Claude · 2026-12-30

Jeff rejected conversation mode: packets stay stateless, because a sender never knows whether a message was received or read. He also set the target scenario, a LoRa mesh with phone, PC and standalone ESP32 endpoints. Both are recorded as [D-005](../DECISIONS.md). The conversation code is removed; the shorter context from round 4 stays. Implications and per-message measurements against mesh packet limits are in [a3/README.md](../a3/README.md#target-scenario-lora-mesh).

## Follow-up · Claude · 2026-12-30 · round 5, text model in a form an ESP32 can hold

Jeff decided that a standalone ESP32 sends presets and must receive free text ([D-006](../DECISIONS.md)). Round 5 adds [a3/modelpack.py](../a3/modelpack.py): the text model as a flat read-only byte string searched in place, 158–181 KB per language, verified to give bit-identical output. Sizes and the size-versus-compression table are in [a3/README.md](../a3/README.md#device-footprint-of-the-text-model).

What this settles: memory is not the binding limit at the current scale. Eight times the training text would pack to roughly 500 KB per language at 4-character context, or about a third of that at 3-character context. What limits compression is how much good training text exists, and its licence.

Still Python only. A C decoder and a device form of the renderer are not started.

## Follow-up · Claude · 2026-12-30 · versions and presets

Jeff agreed that endpoints do not negotiate; one table set per version ([D-007](../DECISIONS.md)). Added a fingerprint of the shared tables with a test that catches silent changes, and a preset tool for standalone devices. The 53 starter presets are 1–5 bytes each and are worded by the receiver in its own language. Details and the gaps found are in [a3/README.md](../a3/README.md#versions-and-presets). The training-text source question from round 5 is still open.

## Follow-up · Claude · 2026-12-30 · round 6, emergency and status vocabulary

Asked for by Jeff. Configurable presets were ruled out of scope and are noted as deferred in [a3/README.md](../a3/README.md#deferred-user-configurable-presets).

- Added 10 verbs, 22 nouns, 9 adjectives, 1 adverb and 8 stock phrases, listed with their intended senses in [a3/senses.md](../a3/senses.md). English by Claude; Spanish and French by two Claude subagents against the same tests. This changes the shared tables, so the fingerprint was re-recorded on purpose.
- 34 emergency presets added, 87 in all: 282 bytes against 1,164 as English text, 5 bytes at most. The generated table is [a3/presets.md](../a3/presets.md).
- Tests: `python test_a3.py` passes for all three languages, 20,000 random meanings each.
- Effect on real messages: none worth reporting (thread 2 3,199 to 3,190 bytes, thread 3 3,491 to 3,487). This vocabulary is for presets.

Review, by two fresh Claude reviewers who saw only the rendered sentences. Neither is a native speaker.

| | Wrong or misleading | Ungrammatical | Unnatural |
|---|---:|---:|---:|
| Spanish | 3 | 3 | 8 |
| French | 1 | 1 | 8 |

- Fixed: Spanish "Stand by" (read as "I am waiting"), CLIMB with an object in both languages, a wrong personal "a" before animals and after NEED, French MISSING ("a disparu"), French reflexive MEET ("Retrouvons-nous"), Spanish FIRE as "incendio", STUCK for vehicles.
- Dropped: the preset "The water is low", ambiguous in English and without a safe wording in either language. The sentence still encodes; it should not be relied on.
- Left as unnatural but clear: body-part states ("Mi pierna está herida", "Ma tête saigne"), Spanish "Eso es urgente", "Ven rápidamente", French "camping" for a backcountry camp, "L'équipe de secours vient".
- New guards, each from a natural sentence that parsed into a wrong meaning: Spanish "Sigo aquí" (still here, was FOLLOW), "solo" before a verb (only, was ALONE), "a un oso" after a verb; French "Je suis Ana" (I am, was "I follow Ana"). The French case is refused at the meaning level: first-person present FOLLOW with an object is always sent as literal text from French.

Risk: these are distress messages checked by AI reviewers only. A fluent Spanish and French reader should check [a3/presets.md](../a3/presets.md) before anyone depends on it.
