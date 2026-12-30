# UCME roadmap

## 1. Measure independent coverage • Next

- Freeze 100 fictional parallel texts using the blind prompt in [CLAUDE.md](CLAUDE.md). Record who had seen the grammar. Keep a second unseen set for later validation.
- Claude scores all three languages using [the evaluation instructions](README.md#contributing). Review minimal pairs and translations with fluent speakers.
- Finish when the proposal file contains per-language coverage, byte totals including fallback, meaning errors and limitations. Publish only shareable evidence.

## 2. Compare alternative grammars • In progress

Status on 2026-12-30: blind coverage for A2 is recorded in [proposal 001](proposals/001-blind-coverage-a2.md). The compositional alternative is profile A3; its baseline and next rounds are in [proposal 003](proposals/003-a3-baseline-results.md).

Claude proposes and implements a compositional design and runs the comparison. Jeff can ask ChatGPT to review a specific tradeoff or assumption. Compare against the frozen baseline on the same messages, including negative statements, questions, names and timing. Document storage costs and migration risks. Jeff selects the next experiment or retains the baseline.

## 3. Verify interoperability • Proposed

Implement an independent decoder, exchange golden packets and test malformed input, unknown profiles and mixed versions. Measure memory, speed and transport overhead on target devices. Resolve every silent change of speaker, negation, quantity, unit or time before considering release.

## 4. Prepare distribution • Proposed

Choose code and dataset licenses, document registry governance and publish reproducible test vectors. Keep emergency dispatch outside experimental translation.

## First independent design review

After Jeff has frozen and scored the blind set, use this assignment unless Jeff directs otherwise.

Review registry.json, ucme.py and results independently. Look for up to three cases where speakers could infer different meanings from the same packet. Inspect person, tense, specificity and politeness. Give a concrete failing input, expected interpretation and regression test for each. Distinguish safe fallback from a wrong meaning.

Propose one compositional alternative to the 20 frames. Show exact bytes for an affirmative sentence, a negation, a question and a sentence with a name. Compare against A2 on identical inputs, including raw fallback, and estimate the extra registry storage. Include a credible reason to reject your proposal. Preserve A2 as a baseline and submit a separate change for Jeff to review.
