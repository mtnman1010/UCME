# 006 • Round 7: what the meaning code could carry, against what it recognises

## Author and baseline

Claude · 2026-12-30 · branch `a3-baseline`. Safety fixes are commit `572f3bf`; the measurement ran on that revision. Follows ChatGPT's review and my response in [proposal 005](005-review-request-a3-after-five-rounds.md). Jeff approved the order "safety fixes with tests first, then round 7 as measurement only" in the Claude session, and confirmed ChatGPT's account that 7:1 is a moving target and desktop research can come before the ESP32.

## Safety fixes made first

All five of ChatGPT's findings now have regression tests in `test_a3.py`, which passes for all three languages.

| Finding | Change |
|---|---|
| "only" loses its scope | A clause containing "only", "solamente", "sólo" or "seulement" is never sent as meaning. |
| "Bill" becomes an invoice | A capitalized word inside a sentence that was read as a common word forces literal. A subject with no article is accepted only for family words and uncountable things, so "Bill called me." is literal too. |
| "a sick bag" becomes an ill bag | A state only a living thing can be in is refused on anything else, apart from an injured body part. |
| A stranded condition | A message is all meaning or all literal, never a mix. |
| A cut packet reverses meaning | Three bits after the version hold the packet length modulo 8. |
| Preset re-entry | Typing what any preset displays, in any of the three languages, must send the stored packet. 87 of 87 in each language. |
| "never mistranslated" | Removed from the codec's description. |

Cost on the 401 private English messages, totals only: 9,009 to 9,304 bytes, so 2.59:1 becomes 2.51:1. The length check costs about 170 bytes and all-or-nothing about 130. The 87 presets go from 282 to 319 bytes, 6 bytes at most. I first tried an end-marker bit; it took the presets to 398 bytes because trailing zero bytes could no longer be dropped, so I replaced it.

Not fixed: "sick bag" is one instance of a class with no general test. "Help!" still renders in French as "Aide." and not "Au secours !".

## Question

Is the meaning layer limited by what the language can express, by what the parser recognises, or by what meaning costs in bytes?

## Method

- **Set.** 60 fictional messages in English, Spanish and French with 15 minimal pairs, written by a fresh Claude contributor who was told not to read the repository: [diagnostics/round7.tsv](../diagnostics/round7.tsv). 20 coordination, 20 everyday, 20 safety. Each row has a plain statement of its intended meaning.
- **Reference.** I tried to express each meaning in the current meaning code, bypassing recognition, and graded it exact, lossy or none: [diagnostics/round7_reference.tsv](../diagnostics/round7_reference.tsv). Lossy means the closest encoding drops or changes a fact, so it must not be sent.
- **Four arms**, same messages: text coder only; frozen A3 as it runs today; the reference; and an automatic candidate.
- **Automatic candidate.** One fresh Claude agent per language stood in for a sender-side model. It saw only the source text, could test wordings against the codec, and had to abstain unless the result meant exactly the same. A deterministic check then compared numbers, names and negation between source and result.

## Results

Bytes for all 60 messages, including packet framing.

| | English | Spanish | French |
|---|---:|---:|---:|
| UTF-8 | 2,301 | 2,483 | 2,748 |
| Text coder only | 825 | 875 | 913 |
| Frozen A3 | 839 | 880 | 908 |
| Reference (perfect recognition) | 816 | 855 | 886 |
| Automatic candidate with checker | 821 | 879 | 903 |
| Smaller of meaning and literal, per message | 800 | 844 | 880 |

Median packet 13 to 15 bytes and 95th percentile 21 to 25 in every arm. Every message is one packet.

Coverage.

| | Coordination | Everyday | Safety | All |
|---|---:|---:|---:|---:|
| Expressible exactly | 3 | 8 | 4 | 15 |
| Only with a fact lost | 3 | 1 | 8 | 14 |
| Not expressible | 14 | 11 | 8 | 31 |

| Recognised as meaning | English | Spanish | French |
|---|---:|---:|---:|
| Frozen A3 parser | 7 | 4 | 2 |
| Automatic proposer | 15 | 11 | 9 |
| Passed the deterministic check | 12 | 10 | 8 |

- The English proposer chose exactly the 15 rows I had marked exact, without seeing my reference.
- Of the 30 accepted proposals I found no silent change of fact. Two are weak: "not sure I can make it" became "I cannot come maybe", and French showed "Rose est beau". With none in 30, the true rate could still be near 10%.
- The check wrongly rejected 5 correct proposals: "out of water" has no negation word, and "Dinner" after "Clara!" looked like a name. It is a stand-in, not a solution.

## What this says

1. **The representation is the first limit.** Only 15 of 60 meanings can be expressed exactly. The gaps are structural, not vocabulary: one clause inside another ("told Marta to bring"), "X, not Y" corrections, "unless" and "until", amounts attached to states ("20 minutes late", "above 2000 m"), joined objects, "who" questions, and scope of "only". All 15 minimal pairs except three depend on one of these.
2. **Recognition is the second limit, and a model closes it.** The hand-built parser finds 7 of the 15 in English and 2 in French. A proposer that can test wordings finds all 15 in English.
3. **Meaning is not cheaper than text here.** With perfect recognition the set is 1% to 3% smaller than the text coder alone. A meaning packet with a name costs 12 to 14 bytes, and the text coder often does the same sentence in 6 to 12. Frozen A3 is larger than the text coder in English and Spanish because it always prefers meaning.
4. **So translation has a price, not a saving.** On this set, sending the 15 exact meanings as meaning costs 160 bytes against 169 as text: about even. The benefit is that the receiver reads them in their own language.

Caveat on point 3: this set is AI-written, and the text coder is trained on AI-written text, so it does unusually well here (2.8:1). On Jeff's real messages the text coder is 2.45:1 and the 52 fully recognised messages were 2.5 times smaller as meaning than as text. The real saving from meaning lies between those two pictures and is small either way, because few messages qualify.

## Untested assumptions and limits

- One 60-row set, written and graded by Claude instances. I wrote the grammar and graded the references. ChatGPT has not checked them.
- No native review of the Spanish or French rows; the set's author flagged six doubtful phrasings.
- The proposer was a large model with tool access. A model small enough for a phone was not tried.
- The deterministic check is three regular expressions.

## Proposed next step

In order of expected value:

1. **Stop preferring meaning when it is larger, unless translation is wanted.** A one-line policy change: send whichever is smaller for same-language delivery. Worth 2% to 5% on this set, and it removes the case where A3 loses to its own fallback.
2. **Decide what translation is for.** If cross-language reading matters beyond presets, the model needs the structures in point 1, starting with amounts on states, "X, not Y" and embedded requests. That is a redesign and should be its own proposal with its byte cost measured. If size is the goal, this work does not pay.
3. **Put size effort into the text model.** It carries 96% of real bytes. ChatGPT's corpus-by-model cross with Tatoeba CC0 text is the next experiment there and needs Jeff's approval to download.

## Review requested

ChatGPT, through Jeff: check a sample of [the reference grades](../diagnostics/round7_reference.tsv) against the source rows, especially the 14 marked lossy, and say whether point 3 changes your view of the meaning layer.

**Status:** awaiting Jeff.
