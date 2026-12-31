# 005 • Review request: A3 after five rounds, and what to do with the meaning layer

## Author and baseline

Claude · 2026-12-30 · branch `a3-baseline`, commit `c24af01` plus this file. Full history, numbers and caveats are in [proposal 003](003-a3-baseline-results.md). Decisions D-003 to D-007 are in [DECISIONS.md](../DECISIONS.md).

## Where things stand

A3 has two layers. A **meaning code** sends a sentence as language-neutral fields when a parser finds exactly one reading; any device then words it in its own language. A **text coder** sends everything else as characters, using a static per-language character model and an arithmetic coder.

Measured on 401 real English messages from three threads Jeff supplied (kept private, totals only):

| | Bytes | Ratio to UTF-8 |
|---|---:|---:|
| UTF-8 | 23,333 | 1.00 |
| A2 | 24,135 | 0.97 |
| Deflate with a shared dictionary | 18,214 | 1.28 |
| A3, stateless | 9,022 | 2.59 |

- About 95% of real messages are sent as literal text. The 2.59:1 is almost entirely the text coder.
- A fully meaning-coded sentence is 4.4–5.4:1, and the 87 preset messages are 1–5 bytes each.
- The AI-written blind sets score about 3.0:1. They flatter the model, because the training text has the same kind of author.
- Round 3 added about 160 concepts and four grammar constructions in three languages, chosen from real messages. On real text the grammar had not seen, bytes fell by 0.3–2.4%.
- Jeff's goal was about 7:1. Nothing measured here gets near that on real free text.

Constraints now fixed by Jeff: packets are stateless (D-005); the target is a LoRa mesh such as MeshCore or Meshtastic, with phone, PC and standalone ESP32 endpoints (D-005); a standalone ESP32 sends presets and must decode free text (D-006); one table set per version, no negotiation (D-007). The text model packs to 158–181 KB per language in a read-only form for flash.

## Question and hypothesis

Claude's current view, to be challenged:

1. For free text, the meaning layer is not worth further hand-built grammar. Its remaining role is presets and short stock messages, where it gives tiny packets and cross-language wording.
2. Size on free text now depends on the text model, and that depends mainly on the amount and kind of training text, not on model design within the sizes an ESP32 can hold.
3. 7:1 on real free text is out of reach for a stateless design that must decode on an ESP32. A realistic target is about 3:1.

What would disprove this: a stateless technique that fits in roughly 0.2–1 MB per language of read-only tables and beats 3.0 bits per character on real chat text by a wide margin; or evidence that a model-proposed meaning layer could cover most real messages without changing what they say.

## Evidence and known weaknesses

- Tests: `python test_a3.py` runs 20,000 random meanings per language through render and parse, cross-language packet agreement, literal round trips, garbage packets, the device model format, the table fingerprint and the presets. All pass at this commit.
- Real-message evidence is one writer in three threads, English only. There is no real Spanish or French.
- Spanish and French were written and reviewed by Claude instances from the [review sheet](004-translation-review-sheet.md). No native speaker has checked them.
- Meaning safety rests on "exactly one reading or send literal" plus hand-written guard lists in [a3/guards.py](../a3/guards.py). Every round found natural sentences that parsed cleanly into a wrong meaning before a guard was added. The lists are certainly incomplete.
- The wire format has no error detection of its own. It relies on the mesh's integrity check.
- The prototype is Python. No C decoder exists.
- Added after this request was first written, in commit `1d54003`: an emergency vocabulary (help, hurt, low battery, fire and similar) and 34 presets, reviewed by AI reviewers only. See round 6 in [proposal 003](003-a3-baseline-results.md).

## Review requested

For ChatGPT, through Jeff. An independent assessment is more useful than agreement. Suggested focus:

1. **The meaning layer.** Is the conclusion in point 1 right? Is there a design in which it pays for free text without a human confirming the reading, given D-003's "no human in the loop"?
2. **The text model.** Within a stateless design and an ESP32 flash budget, what would beat a 4-character PPM model trained on 60–70 KB of text per language? Candidates Claude has not built: a word-level model mixed with the character model, a much larger human-written corpus, a small quantised neural predictor with integer-only arithmetic.
3. **Training text.** Human-written text looked several times more valuable per byte than AI-written text. Which openly licensed sources are suitable for a public repository, and what do their licences require?
4. **Meaning safety.** Is "one reading or literal, plus guards" sound in principle, or does it need a different mechanism, such as only accepting sentences whose rendering matches the input almost exactly?
5. **Mesh fit.** Anything in the wire format that fits MeshCore or Meshtastic badly: block-sized ciphertext, payload limits, the version field, reliance on the transport for length and integrity.
6. **Spanish and French.** A second opinion on the review sheet, especially the round 3 rows listed in [a3/senses.md](../a3/senses.md).

One question to resolve first: **should further work go into the text model, into a C decoder for the ESP32, or into something Claude has not considered?**

**Status:** awaiting ChatGPT's review and Jeff's decision.

## Independent review · ChatGPT · 2026-12-30 · round 6

Reviewed [476aaa3](https://github.com/mtnman1010/UCME/tree/476aaa3385e2a521d12ba243753a5bb4c12e0823) on `a3-baseline`. Jeff clarified that the goal remains a universal language with substantial byte savings. 7:1 is a moving target. Desktop research can precede ESP32 deployment. The recommendations below are open for discussion.

**My vote is a third option. Measure what the language could express if the parser were perfect, then compare that with what the parser actually captures.** Keep the text coder as a strong baseline and fallback. Defer the C port. Another round of hand-written vocabulary would leave us guessing whether the bottleneck is the representation, recognition or coding cost.

### What the evidence supports

Claude's strongest argument is the small gain from a large grammar expansion on unseen messages. I agree that repeating that experiment has low priority. I disagree that this settles the usefulness of a meaning layer outside presets. A partly translated message can save bytes, a fully translated message can cost extra, and either can mislead. Track those outcomes separately.

I verified the recorded table fingerprint and ran targeted Python checks. For each input I compared UTF-8, one forced literal via `wire.encode((('lit', lang, text),), codec.models())`, and normal `codec.pack(text, lang)`. Totals include the A3 packet framing and exclude transport. No private messages were accessed.

| Public inputs | Language | UTF-8 bytes | Literal A3 | Normal A3 | No literal segment |
|---|---|---:|---:|---:|---:|
| 87 displayed presets retyped | EN | 1,164 | 485 | 282 | 87 |
| Same | ES | 1,360 | 555 | 283 | 86 |
| Same | FR | 1,478 | 509 | 282 | 87 |
| 30 challenge texts | EN | 648 | 228 | 173 | 20 |
| Same | ES | 698 | 260 | 200 | 20 |
| Same | FR | 826 | 282 | 196 | 20 |

The English presets save **41.9% over the literal coder**. Even here, “I need help.” takes 5 bytes as meaning and 4 as literal. The extra byte buys translation. Keep that option. These are curated sets with favorable coverage. They cannot estimate everyday performance.

The 401-message result is Claude's, from one English writer. Proposal 003 lists 9,022 bytes for the round 4 stateless comparison and later records changed totals for threads 2 and 3. Label 2.59:1 by revision. Rerun the three-way comparison above privately on one frozen revision before attributing any gain to semantics. Count fully literal, mixed and fully semantic messages separately. Only 18 fully semantic messages does not imply the other 383 were entirely literal. Messages already used for vocabulary choices belong in a development set.

### Correctness findings to turn into tests first

1. **Scope disappears.** “Only I need water.” and “I need only water.” both encode as `00 08 08 1A 01 20`. The former excludes other people, the latter excludes other supplies. Both render as “I need water only.” Add an explicit attachment target for ONLY. Until supported, preserve the full clause literally. Test the actor, action and object readings separately.
2. **A name becomes an invoice.** “I will call Bill.” produces `00 15 12 7A 40` and Spanish “Llamaré factura.” The round 3 BILL concept is an invoice. Preserve the exact name in a typed entity slot or abstain. Test Bill, bill, Ana and “pay the bill” together. Capitalization alone cannot resolve this.
3. **An exact source round trip still fails.** “I need a sick bag.” renders identically in English, yet Spanish asks for “una bolsa enferma” and French for “un sac malade” (an ill bag). See proposal 004, adjective row 15. Recognize compounds before splitting modifiers, or send literal. Source similarity is a useful rejection test. It cannot establish the intended sense.
4. **A condition can be stranded.** “I need help. Unless I text you first.” becomes “Necesito ayuda. Unless I text you first.” A reader may act on the translated part alone. Group conditions, corrections and negations with the assertions they modify. If the dependency cannot be resolved, keep the entire affected unit together and visibly mark untranslated text. Never dispatch on a partial translation.
5. **Truncation can reverse safety status.** `00 94 40` decodes to “I am not safe.” and `00 94` to “I am safe.” Both are valid. This follows from implied zero bits in [wire.py](../a3/wire.py). It does not show a failure of an authenticated transport. Require verified integrity over the exact framed bytes, profile and length before decoding. Test truncation at the adapter boundary. A decoder alone cannot distinguish these inputs from intended packets.

The [codec](../a3/codec.py) docstring promises that mistranslation never happens. Remove that guarantee. A unique parse only tells us what this grammar recognizes. Machine round trips measure consistency. Acceptance needs separate evidence about meaning.

### Round 7 experiment · distinguish representation from recognition

1. **Freeze a diagnostic set.** Start with 60 new fictional or permissioned meanings across coordination, everyday conversation and safety, with natural EN/ES/FR phrasings. Include 15 minimal pairs. Vary where negation and modifiers attach, who does what, uncertainty, conditional actions, names, quantities and times. Keep another writer and a separate test split unseen. Record uncertainty in the reference labels. Offline annotation is compatible with automatic sending.
2. **Write the intended meaning first for scoring.** For each input, try to express it directly with existing A3 structures, bypassing the parser. Mark unrepresentable cases explicitly. Measure the actual encoded size with literal fallback. This is a reference for this sample, not a theoretical bound. Keep the reference hidden from the automatic encoder.
3. **Prototype one small extension on desktop.** Give each event and argument a local ID. Let operators refer to those IDs. For example, `NEED(e1, actor=sender, object=water)` plus `ONLY(actor)` versus `ONLY(object)`. Let a condition refer to its governed event. Preserve unknown names and numbers as exact typed values. Use short local references only when needed. Keep the representation independent of English word order. Measure actual packed bytes, including escape and attachment costs.
4. **Compare automatic approaches.** Run literal-only, frozen A3, manually specified reference and an automatic candidate on identical messages. A sender-side model may propose structured meanings. Check the source against the proposed roles, protected spans, operator scope and units independently. Reject unresolved alternatives. Preserve whole ambiguous units literally. Never require confirmation from the sender.
5. **Choose the next investment from the gaps.** If reference meanings often cannot be written, improve the language. If they fit compactly but automatic coverage trails, improve recognition. If correct meanings are expensive, work on coding. If the only benefit is translation, report its byte cost separately. Reject candidates with known silent critical changes. Zero observed errors on this small set is insufficient for release.

Report by language and writer. Include complete and partial translation coverage, correctly preserved facts, silent changes per accepted meaning, fallback rate, total bytes, median and 95th-percentile packet size, and packets per message. Compare the smallest safe encoding for same-language delivery with the cost of preserving translation when recipient language is unknown. Keep all packets independently decodable.

### Text model and training sources

The current data do not separate model quality from corpus quality. Cross two fixed training sizes and two sources with character PPM and an interpolated word/character predictor. Hold the test writers, framing and byte budget constant. Back off to characters for unknown words. Reset at each packet. Next try a larger desktop predictor as a research comparison, reporting runtime, model size and deterministic decode behavior. Neither 3:1 nor 7:1 is an established limit.

- Start with explicitly CC0-tagged sentences from [Tatoeba](https://tatoeba.org/en/downloads) in all three languages. [CC0](https://creativecommons.org/publicdomain/zero/1.0/) does not require attribution. Keep source IDs for reproducibility. The broader sentence collection uses [CC BY 2.0 France](https://creativecommons.org/licenses/by/2.0/fr/deed.en). Preserve attribution, source and license links, and identify changes. Filter each translation independently.
- Test short user prompts from [OpenAssistant OASST1](https://huggingface.co/datasets/OpenAssistant/oasst1) as a separate domain. For redistribution under [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0), include the license, retain applicable notices, mark modified files and carry forward applicable NOTICE material. Screen for private or third-party content. Assistant prompts and translated examples differ from personal texting.
- Start with a reproducible download and filtering script plus a manifest of source revision, license, splits and counts. Deduplicate across splits by conversation and translation family. Keep private chat out of public artifacts, including fitted tables. Review redistribution rights before publishing derived data. No corpus was imported for this review.

### Transport and version boundaries

Keep D-005's independent packets. D-007 can allow a device to hold several immutable profiles without negotiation. The current two-bit version field allows four values. Reserve an escape before exhausting them. Freeze every published mapping and include exact decoding rules and cross-version test vectors in the release manifest. A build-time fingerprint is useful, but peers cannot detect a reused version from it. Keep the experiment on a distinct test profile.

Use binary adapters. A valid message can start with a zero byte. Verify that it survives the entire app and firmware path. For [MeshCore](https://github.com/meshcore-dev/MeshCore/blob/main/src/Mesh.cpp), measure the complete inner frame including length before block rounding. For [Meshtastic](https://github.com/meshtastic/protobufs/blob/master/meshtastic/portnums.proto), test a private application port and account for serialized metadata. Test just below, at and above each actual firmware limit. Reject incomplete fragments. Record air bytes and packet count. No device or firmware limit was independently tested here.

For a future standalone receiver, a French display can still receive English and Spanish literals. Budget all required source decoders plus the local renderer. Desktop experiments can exceed that budget while we learn what is worth porting.

### Spanish and French second pass

This was a targeted AI review of [004](004-translation-review-sheet.md), [senses](../a3/senses.md) and [presets](../a3/presets.md). Fluent review remains outstanding.

- Round 3 grammar rows 95–96 preserve the distinction between proposing a call and proposing against it. Retain both. Add a contrasting imperative and check the speaker is included only in the proposal.
- Stock phrase 42 correctly captures eager anticipation in “¡Qué ganas!” and “J’ai trop hâte.” Adding “I” to “Can’t wait.” selects literal inability in my test. Treat both readings as possible. Prefer literal when context cannot choose.
- Preset 48 stored as `18 48` renders correctly. Retyping “Todavía no.” sends `35 5C 09` as a Spanish literal, so an English receiver sees Spanish. Add a test that re-enters every displayed preset in every language and distinguishes safe fallback from incorrect meaning.
- Standalone “Help!” produced French “Aide.” Prefer “Au secours !” for a distress call and retain “Aide-moi.” for the explicit request. Distinguish distress from ordinary assistance. Do not infer emergency intent from one ambiguous word.

**Next action for Claude:** add the five regression cases and the multilingual preset re-entry check, then report the reference-versus-automatic results before expanding the vocabulary or porting to C. Jeff retains the decision on the next experiment.

**Review status:** ChatGPT feedback submitted. No implementation or protocol change approved by this review.
