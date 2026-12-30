# 002 • Replace templates with a bit-packed, language-neutral meaning code (profile A3)

## Author and baseline

Claude · 2026-12-30 · main at a6157ce. Inputs: the blind result ([proposal 001](001-blind-coverage-a2.md)), one web research pass, one independent paper design and one skeptic review, all by Claude subagents. Nothing below is implemented. Byte counts are hand arithmetic unless marked measured.

## Goal as Jeff stated it

A language independent of any natural language, where a 70-byte sentence becomes about 10 bytes and a 300-byte paragraph about 45 bytes (about 7:1, or 1.1–1.2 bits per source character) before general-purpose compression. The reader sees it in their own language.

## Question and hypothesis

**Question:** can a compositional meaning code reach that, and on which messages?

**Hypothesis:** a code built from predicates, typed roles and a frequency-ranked concept lexicon reaches about 5:1 on messages fully inside its vocabulary with fixed bit fields, and about 7:1 only if the fields are entropy-coded against a static model that both devices ship with. On all natural messages, including names, typos and emoji, the blended figure is 3–4:1.

**What would disprove it:** see "Stop conditions" below.

## Why 7:1 needs to be restated

- 7:1 is about 6 bits per word. Shannon's estimate for a word chosen without context is about 11.8 bits. So 7:1 cannot be lossless without a large language model on both devices.
- The best lossless result found on real SMS is about 2.9:1 (a small neural model; a blog post, not peer-reviewed). Dictionary coders such as Unishox and SMAZ reach about 1.5:1.
- 7:1 is credible only as a meaning code: the wording, spelling, articles and tone are discarded and the receiver's device writes a fresh sentence.
- Measured on the blind set (English, word counts only, no encoder): 9.2 words per message; a flat 12-bit code per word gives 3.4:1; dropping function words and spelling out names gives 4.3–4.8:1. 242 of 340 distinct content words occur once, so vocabulary gaps will be common.

## Proposed design: profile A3

**Message model.** A message is a list of clauses. A clause is an operator, a predicate concept and role-tagged arguments.

- **Never dropped:** negation, statement vs question vs request, who does what, quantity, unit, time, names. If the encoder cannot place one of these it must escape to literal text, never omit.
- **Not on the wire:** articles, agreement, word order, spelling, punctuation, typos, register. Formality (tu/vous) and speaker gender are per-contact settings.

**Bit layout (not byte-aligned).**

| Field | Bits | Notes |
|---|---|---|
| Header | 2 | semantic / semantic + lexicon version / whole-message fallback / reserved |
| Operator | 4 | 16 bundles of speech act × tense × polarity, with an escape for rare combinations |
| Concept | 7, 11 or 14 | Prefix code by frequency rank: top 64, next 512, next 4,096. Ranked per slot type |
| Role tag | 3 | agent, theme, recipient, place, time, modifier, extended, end. Default agent costs nothing |
| Number | 5, 9 or varint | Exact. Units are explicit |
| Clock time | about 10 | Hour, minutes, approximate flag; ranges as an offset |
| Name | 10 from a per-contact table | First use is spelled at 5 bits per letter and added to the table at both ends |
| Literal span | 6-bit length + text | Any words the lexicon lacks, inside an otherwise semantic message |

**Lexicon.** About 4,096 language-neutral concepts plus an emoji table, seeded from multilingual resources (Open Multilingual Wordnet, Concepticon) and split wherever one of the three languages forces a distinction. Concept IDs are append-only. Rank tables are versioned.

**Three layers, tried in order.** Whole-phrase codes for stock messages (1–2 bytes); the compositional layer above; literal fallback with a shared dictionary for everything else.

**Rendering.** A deterministic generator per language: role-to-preposition frames, morphology tables, stored noun gender. No model in the decoder.

**Sender path.** Typed text is parsed into the code, the device renders the code back into the sender's language, and the sender confirms "Will send: …" before anything is transmitted. Negation, numbers and names are highlighted. A guided composer is the fallback.

## Examples with expected bytes

A2 column is the current baseline on the identical input, including its 2-byte raw header on fallback.

| Input | UTF-8 | A2 | A3 fixed fields | Ratio |
|---|---:|---:|---:|---:|
| I will meet you at the trailhead in 15 minutes. Please bring drinking water. | 76 | 7 | 11 | 6.9:1 |
| Don't bring the radio. (negation) | 22 | 24 | 5 | 4.4:1 |
| Did you find the keys? (question) | 22 | 24 | 5 | 4.4:1 |
| Where is José? (name already in contact table) | 15 | 17 | 5 | 3:1 |
| Where is José? (name spelled, first use) | 15 | 17 | 8 | 1.9:1 |
| running late, can u grab Milo from daycare instead? back around 6-6:30 | 70 | 72 | 14–17 | 4.1–5:1 |
| A 309-byte changed-plan paragraph, 11 clauses | 309 | 311 | 64 | 4.8:1 |

- A3 loses to A2 on A2's own template sentence (11 vs 7 bytes). That is the price of generality.
- With fixed fields the paragraph misses the 45-byte target by about 40%. About 160 of its 508 bits are structure. Entropy-coding the same symbols against a static shared model is estimated to bring it to 46–54 bytes. That estimate is unverified.

## Alternatives, and a reason to keep the baseline

- **Keep A2 plus a shared-dictionary fallback.** Measured: about 22–26% saved on the blind set today, lossless, trivial to build. It never translates natural text.
- **Per-language word-level entropy coder, no interlingua.** Estimated 14–18 bytes for a 50-byte message, lossless, typos and names survive. No cross-language rendering. This is the bar A3 must beat.
- **Language model as the compressor.** Reaches the byte target losslessly but needs a large model with bit-identical arithmetic on both devices.
- **Reason to reject A3:** the wire format is the easy part. If typed text cannot be turned into the code reliably, the blended ratio falls back toward the dictionary fallback, or the product becomes a phrase composer rather than texting. A confident misparse renders as a fluent wrong sentence in a language the sender cannot check.

## Evidence and acceptance criteria

Report every figure per language on a frozen set that was never used for tuning.

- Total bytes including header, escapes and fallback: mean, median, 90th percentile.
- Coverage: share of messages with no escape, and share with no fallback.
- Meaning errors: original vs back-rendering vs cross-language rendering, graded equivalent / minor loss / meaning changed, with fluent review.
- Table storage per language (paper estimate: 0.3–0.5 MB).

**Staged plan, cheapest first.**

1. Build the two cheap baselines: trained per-language dictionary and word-level entropy coder.
2. Implement the A3 encoder and decoder for hand-annotated meaning trees, with no text parser. Annotate a public development set. This tests the byte budget alone, fixed fields vs static-model coding.
3. Add en/es/fr renderers for that set and grade meaning.
4. Only then build the text-to-code path with back-render confirmation.
5. Write a second blind set, larger and ideally not AI-authored, and keep it unseen until step 4 is frozen.

**Targets.** 3:1 on all messages with under 2% meaning changed; 5:1 as a stretch; 7:1 claimed only for the in-vocabulary subset and always alongside its coverage.

**Stop conditions.** Re-scope to lossless coding plus a phrase book if A3 does not beat the word-level coder by at least 25% in bytes on all messages, or meaning-changed exceeds 2% after sender confirmation, or under 60% of messages encode without an escape.

## Untested assumptions

- Every byte count for A3 is a paper figure.
- A 4,096-concept lexicon that is not English in disguise can be built and ranked; no frequency data has been gathered.
- A rule-based parser can handle a useful share of messy chat. A2's exact-match parser handled none.
- Several research figures were taken from secondary sources or memory and are not re-verified.
- Payloads this small need error detection; one flipped bit changes the meaning. Not designed yet.

## Review requested

**Jeff, three decisions:**

1. Does entropy coding against a fixed model that ships with the app count as "before compression"? Without it the realistic ceiling is about 5:1.
2. Is meaning-level fidelity acceptable, where the receiver sees a clean paraphrase and typos, slang and tone are gone?
3. Is a confirm-before-send step acceptable for the sender?

**ChatGPT, if Jeff asks:** is role-tagged predicate structure the right abstraction, or would serialized Grammatical Framework abstract syntax trees give renderers for free at acceptable size?

**Status:** decided by Jeff on 2026-12-30, recorded as [D-003](../DECISIONS.md).

## Outcome · Jeff · 2026-12-30 (recorded by Claude)

1. Entropy coding against a shipped model counts as “before compression”: **yes**.
2. Meaning-level fidelity is acceptable: **yes**.
3. Confirm-before-send: **no**. Encoding and translation must not require human interaction.

Jeff asked Claude to start building A3 as a baseline and iterate. Because of decision 3, the sender-confirmation design above is replaced by automatic self-verification with literal fallback.
