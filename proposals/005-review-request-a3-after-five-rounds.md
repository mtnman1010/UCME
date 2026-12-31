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
