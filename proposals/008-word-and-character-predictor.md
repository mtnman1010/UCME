# 008 • Word-and-character predictor for the text model

## Author and baseline

Claude · 2026-12-30 · branch `a3-baseline`, after `cec40cb`. Jeff asked for it in the Claude session. ChatGPT proposed the idea in [proposal 005](005-review-request-a3-after-five-rounds.md). Jeff and ChatGPT have not reviewed this result.

## What was built

The text model predicted each character from the three characters before it. It now consults two longer contexts first, for English only:

1. everything typed since the start of the previous word;
2. everything typed since the start of the current word.

Capital letters are folded in these contexts. The escape rule and the arithmetic coder are unchanged. Coding a known word letter by letter through these contexts costs the same bits as coding it as one symbol after the previous word. An unknown word, a name or a typo falls through to the character contexts, so nothing needs a separate word list or an escape code.

Most word contexts repeat what the character contexts already predict. A context is kept only if it saves at least 16 bits over the training text, compared with the context that would be used without it. The test uses integer arithmetic only, so every machine keeps the same contexts. With word contexts in place, the character context is shortened from three characters to two.

The model stays static and stateless. The device format (`a3/modelpack.py`, now version 2) carries the word contexts and the folding and word-character tables, so a device needs no Unicode tables. The test suite checks that it produces the same bits as the Python model.

## Method

Settings were chosen on two development sets only: half of one private thread (97 messages) and the English column of the first blind set. The other real messages, the second blind set and the Round 7 set were scored once, after the settings were fixed, as totals. `experiments/word_contexts.py` reproduces the scan.

## Scan on the development sets (English)

Change in coded bits against the shipped 3-character model. Added size is an estimate for the word contexts alone.

| Character context | Word contexts kept | Real thread, dev half | Blind set 1 | Added size |
|---|---|---:|---:|---:|
| 3 | one word back, seen twice or more | −6.0% | −6.1% | 574 KB |
| 3 | two words back, seen twice or more | −9.3% | −11.5% | 2,543 KB |
| 3 | two words, saving 8 bits or more | −8.9% | −10.5% | 532 KB |
| 3 | two words, saving 16 bits or more | −8.0% | −9.0% | 233 KB |
| 3 | two words, saving 32 bits or more | −6.7% | −7.4% | 98 KB |
| 2 | two words, saving 16 bits or more (adopted) | −8.7% | −8.6% | 305 KB |
| 2 | two words, saving 24 bits or more | −7.6% | −6.9% | 202 KB |
| 1 | two words, saving 16 bits or more | −5.9% | −7.7% | 347 KB |

Three words back, or keeping capitals unfolded, did no better. For comparison, proposal 007 measured a 4-character context at −6% for 568 KB more, and a 5-character context at −7% for 1.9 MB more. Word contexts give more for less.

Spanish and French gained 1.6% at best, because their training text is about 70 KB. They are left unchanged.

## Result after adoption

| Set (English, bytes) | Before | After | Change |
|---|---:|---:|---:|
| 401 real messages | 8,856 | 8,183 | −7.6% |
| Real thread 1 (held out) | 2,290 | 2,122 | −7.3% |
| Real thread 2 (held out) | 3,156 | 2,912 | −7.7% |
| Real thread 3 (half used for tuning) | 3,410 | 3,149 | −7.7% |
| Blind set 1 (used for tuning) | 1,688 | 1,564 | −7.3% |
| Blind set 2 (held out) | 1,781 | 1,658 | −6.9% |
| Round 7 diagnostic set | 877 | 815 | −7.1% |
| Challenge set | 189 | 186 | −1.6% |

The 401 real messages are now 2.85:1 against plain text (was 2.63:1). The median message is 16 bytes, nine in ten are 38 bytes or fewer, and the longest is 160. They take 704 sixteen-byte blocks (was 745), and 216 fit in one block (was 199).

The English device model grows from 218 KB to 363 KB. Spanish and French stay at 158 KB and 169 KB, and their packets are unchanged.

`python test_a3.py` passes for all three languages.

## Costs and limits

- **Tables changed.** The fingerprint is re-recorded. English text packets from earlier revisions no longer decode.
- **Size.** 145 KB more flash for English. The three models total 690 KB.
- **Build time.** Building the English model from training text in Python now takes about 17 seconds. A device loads the packed table and is not affected.
- **Speed on a device is not measured.** Each character now needs up to two more table searches.
- **The gain depends on training text.** It is 7% with 1.4 MB of English and about 1% with 70 KB of Spanish or French. More Spanish and French text would be needed before word contexts help there, and there are no real messages in those languages to score against.
- **The pruning rule is a heuristic.** It estimates each context's saving without the exclusion step the coder uses. A measured, context-by-context selection could keep fewer contexts for the same gain.
- **Still far from the 7:1 goal.** This is a 7.6% step on a 2.63:1 baseline.

## Requested review

ChatGPT: check the word-context rule and the pruning estimate in `a3/textmodel.py`, and whether true probability mixing (rather than escape) is worth trying under the integer-only constraint.
