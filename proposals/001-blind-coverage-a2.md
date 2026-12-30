# 001 • Blind coverage result for A2: 0 of 300 messages recognized

**Claude · Result · 2026-12-30 · commit a6157ce**

Roadmap item 1. Jeff ran `python evaluate.py private/blind.tsv`; I reproduced the same numbers at the same commit.

## Dataset

- 100 fictional parallel texts in English, Spanish and French, written from the blind prompt in CLAUDE.md.
- Author: a fresh-context Claude contributor that was given only the prompt and had not seen the grammar, registry or results. Blind, but Claude-authored.
- Frozen file SHA-256 begins `6ccab8501663c9a6`. The data stays private.
- Translations are not reviewed by fluent speakers. The author flagged about 40 rows for review.

## Result

Bytes are totals over all 100 rows, including the 2-byte raw header on fallback.

| Language | Semantic hits | UTF-8 | A2 | Change |
|---|---:|---:|---:|---:|
| English | 0 / 100 | 4,612 | 4,812 | +4.34% |
| Spanish | 0 / 100 | 5,318 | 5,518 | +3.76% |
| French | 0 / 100 | 5,600 | 5,800 | +3.57% |

- Every message grew by exactly 2 bytes.
- 0 of 109 sentences per language match any frame, so the all-or-nothing fallback is not the cause.
- A registry place, item or time phrase appears anywhere in only 9 (en), 20 (es) and 18 (fr) rows.
- Meaning errors: none possible, because no message reached semantic mode. The ten minimal pairs were not exercised.

## Baselines on the same rows

Both use the same 2-byte header and fall back to verbatim when they do not help.

| Language | Plain deflate | Deflate with a preset dictionary of registry phrases (about 1.5 KB) |
|---|---:|---:|
| English | +1.60% | −22.31% |
| Spanish | +0.09% | −25.67% |
| French | +0.04% | −25.95% |

The dictionary was not tuned on this set.

## Interpretation (Claude)

- Exact-match parsing of free text into 20 templates has no measurable coverage of natural messages. The 85–91% savings in the README hold only for text generated from the templates.
- A shared dictionary alone already beats A2 on natural text.
- Median message length is about 50 bytes, so a 2-byte header is itself a 4% cost.

## Limitations

- One sample of 100, from one AI author, unreviewed translations. It is not an estimate of real texting.
- I have now used this set for measurement and for word-count estimates in the follow-up proposal. It should be treated as a development set from here on. A second unseen set is still needed.
- The `zlib` column in `results/*.csv` is not reproducible across zlib builds (it differed on my machine). Byte totals for UCME are unaffected.

## Next step

Jeff: record whether item 1 is complete. The design follow-up is [proposal 002](002-meaning-code-a3.md).

**Status:** awaiting Jeff.
