# Independent review for UCME

## Round 1 • Give Claude only this paragraph before sharing the repository

Create 100 original fictional short texts in parallel English, Spanish and French. Return a UTF-8 TSV with headers en, es, fr. Use natural phrasing and preserve intent. Cover everyday chats, changed plans, outdoor coordination, pet tracking and equipment. Include ambiguity, names, typos, emoji, negation, time ranges and changes in who does what. Include ten minimal pairs within the 100 rows where a small edit changes the meaning. List the paired row numbers separately. Do not optimize for any codec. Flag translations needing fluent review.

## Round 2 • After Jeff has saved and scored the blind set

Review registry.json, ucme.py and results independently. Identify three cases where speakers could infer different meanings from the same packet. Inspect person, tense, specificity and politeness. Give a concrete failing input, expected interpretation and regression test for each. Distinguish safe fallback from a wrong meaning.

Propose one compositional alternative to the 20 frames. Show exact bytes for an affirmative sentence, a negation, a question and a sentence with a name. Compare against A2 on identical inputs, including raw fallback, and estimate the extra registry storage. Include a credible reason to reject your proposal. Preserve A2 as a baseline and submit a separate change for Jeff to review.

## Decision record

For each proposal record the issue, before/after examples, language-specific coverage, total bytes including fallback, meaning errors, compatibility, reviewer concerns and Jeff's decision. Any silent change of speaker, negation, quantity, unit or time blocks release. No experimental translation should drive emergency dispatch.
