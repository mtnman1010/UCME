# Training text sources

The text models are built from every `{language}_*.txt` file here, one message or sentence per line. Changing any of them changes what packets mean, so the table fingerprint must be re-recorded on purpose (`python -m a3.tables --write`).

| Files | Source | Licence |
|---|---|---|
| `en_1..5.txt`, `es_1..5.txt`, `fr_1..5.txt` | Written for this project by Claude subagents: 1,500 fictional messages per language. | Same as the repository. |
| `en_tatoeba_cc0.txt` | [Tatoeba](https://tatoeba.org/en/downloads), English sentences tagged CC0, from `exports/per_language/eng/eng_sentences_CC0.tsv.bz2`, downloaded 2026-12-30. | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/): no attribution required. |

`en_tatoeba_cc0.ids` lists the Tatoeba sentence id of each line of `en_tatoeba_cc0.txt`, in the same order.

Filtering applied to the Tatoeba file: 100 characters or fewer; only characters already in the models' alphabet; whitespace collapsed; exact duplicates removed; sorted by sentence id. 30,542 of 41,516 sentences remain, 1.31 MB. The sentences were not read or screened individually.

Spanish has only 37 CC0 sentences on Tatoeba and French has no real messages to score against, so both still use the AI-written text alone. Results are in [proposal 007](../../proposals/007-training-text-tatoeba-cc0.md).
