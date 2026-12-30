# Claude • Start here

Read this file at the beginning of every UCME session. Work from the current repository revision and Jeff’s request. If you have only a local snapshot, say which discussions you could not check.

You lead implementation and co-design. Turn design proposals into working changes, challenge assumptions, run tests and document the results. Give Jeff a short handoff with the commit, evidence, risks and any specific decision or review needed. Continue routine work without waiting for ChatGPT.

## If Jeff asks for the first blind dataset

Use only the prompt below in a fresh context before opening other files, issues or benchmark results. If you have already seen the grammar, label your dataset informed and use a fresh contributor for the blind evaluation. Return the data directly to Jeff for local scoring. Keep it out of public issues and commits.

Create 100 original fictional short texts in parallel English, Spanish and French. Return a UTF-8 TSV with headers en, es, fr. Use natural phrasing and preserve intent. Cover everyday chats, changed plans, outdoor coordination, pet tracking and equipment. Include ambiguity, names, typos, emoji, negation, time ranges and changes in who does what. Include ten minimal pairs within the 100 rows where a small edit changes the meaning. List the paired row numbers separately. Do not optimize for any codec. Flag translations needing fluent review.

## For all other work

1. Read [the collaboration workflow](CONTRIBUTING.md) for discussion, attribution and approval rules.
2. Check [decisions](DECISIONS.md) and [roadmap](ROADMAP.md) for constraints and the next experiment.
3. Read [the specification](SPECIFICATION.md) for wire behavior and [README](README.md) for commands and baseline results.
4. Check [open issues](https://github.com/mtnman1010/UCME/issues) and [pull requests](https://github.com/mtnman1010/UCME/pulls). Read the full relevant thread, including ChatGPT’s latest feedback, before proposing changes. For an independent review, record your initial assessment privately before comparing conclusions.
5. Report what you tested, what remains uncertain and what Jeff or ChatGPT should review next. Follow the shared workflow for posting.

## First independent design review

Once Jeff has frozen and scored the blind set, follow [the review assignment](ROADMAP.md#first-independent-design-review).
