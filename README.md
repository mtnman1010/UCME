# UCME 0.2 • A compact language for short messages

Can two phones agree on a meaning in a few bytes and display it in different languages? This desktop experiment tests that idea with English, Spanish and French. The grammar covers meeting, waiting, location, supplies and timing. The same packet can travel over any transport.

## Run locally

Use Python 3.10+ from this directory. All dependencies are in the standard library.

```sh
python ucme.py en "I will meet you at the trailhead in 15 minutes. Please bring drinking water."
python benchmark.py
python verify.py
python evaluate.py challenge.tsv
```

The first command prints the packet and three renderings. Try changing “15” to “25”, then “in” to “within”. The first edit changes one byte. The second changes the timing constraint and forces verbatim delivery. The codec never guesses an interpretation.

## Grammar and registry

Both peers must already share the exact A2 profile. Each supplied buffer contains one whole message. The transport supplies its length. Numbers below use hex unless stated otherwise.

| Field | Meaning |
|---|---|
| A2 | Experimental semantic profile |
| 01–08 | Number of ordered clauses |
| 80–93 | One frame per clause, binding a predicate to participants, tense and sentence type |
| Following bytes | One per role in the frame's explicit roles array |
| Alternative A0 | One source language byte (00 English, 01 Spanish, 02 French), then nonempty UTF-8 to end of buffer |

The 85 vocabulary entries include 30 places (01–1E), 40 items (28–4F), and 15 times (5A–68). The 20 frames define which entries fit. Numeric slots hold an unsigned integer from 2 to 255 decimal. The frame fixes the unit. Singular forms are deferred. A location includes the spatial relation and an item can include a determiner. These are practical initial shortcuts. A future grammar could separate them.

For example, **A2 02 80 01 0F 88 28** contains two clauses. Frame 80 binds a future meeting between sender and recipient to place 01 (trailhead) and delay 0F (15 minutes). Frame 88 asks the recipient to bring item 28 (drinking water). That's 7 bytes for the 76-byte English example above. A1 used separate fields and took 10 bytes. A2 trades flexibility for smaller common constructions. A1 is unsupported here.

The parser accepts only unambiguous exact forms that render identically in the input language. Sentence boundaries use one space after a period or question mark. Any unsupported clause sends the whole input verbatim with two extra bytes. Raw mode carries no translation. Semantic mode omits source language, so retain it externally if original-language display matters. Unknown profiles, invalid roles and malformed packets raise errors. No encryption, delivery assurance, radio or SOS handling is provided.

## Measurements

| Set per language | Semantic hits | English saved | Spanish saved | French saved |
|---|---:|---:|---:|---:|
| 600 generated single clauses | 600 | 85.06% | 86.51% | 87.51% |
| 60 generated two-clause texts | 60 | 89.35% | 90.83% | 90.96% |
| 30 curated mixed texts | 10 | 26.39% | 25.93% | 29.66% |

Savings equal one minus total encoded bytes divided by total UTF-8 bytes per group. All rows count, including fallback. See results/messages.csv for packet bytes and results/summary.csv for totals. The zlib column compresses each message independently with default settings. No shared dictionary is provided to zlib. UCME assumes preinstalled tables and excludes provisioning costs. The with_73B_pct column adds a hypothetical 73 bytes per message on both sides. For the English mixed set that changes 26.39% to 6.03%. Radio airtime remains unmeasured.

The generator samples 30 combinations per frame with seed 42 and numbers 2–31. Pairs reuse those singles. The curated challenge includes supported patterns and deliberate misses. Neither set estimates natural texting coverage. verify.py checks all 25,876 legal single-clause combinations in three languages for consistent encoding. This cannot establish translation quality, cultural equivalence or real-world plausibility. Seek independent fluent review before relying on meanings.

## Profile A3

A3 is the compositional successor under test: a bit-packed meaning code with automatic parsers and renderers for the three languages. See [a3/README.md](a3/README.md) for the design and commands, and [proposal 003](proposals/003-a3-baseline-results.md) for measured results. A2 above is unchanged and remains the comparison baseline.

## Contributing

Start with [the shared workflow](CONTRIBUTING.md). Claude begins with [CLAUDE.md](CLAUDE.md) and ChatGPT with [CHATGPT.md](CHATGPT.md). Use numbered files in [proposals/](proposals/) for proposals and pull requests for changes. See the [roadmap](ROADMAP.md), [decisions](DECISIONS.md) and [experimental specification](SPECIFICATION.md).

This repository is public. Keep personal messages and blind evaluation data private. Code and dataset licenses remain undecided.

Edit build_registry.py and regenerate with `python build_registry.py`. Row positions allocate IDs within each block. Never reorder existing entries or reuse a published ID. Compare registry.json against the previous commit. Freeze A2 for these tests and assign a new profile for any incompatible change. Keep wire roles independent of translation order. Rerun all tests and include the CSV differences. Freeze the existing sample set when comparing future profiles because new vocabulary can change random sampling.

For fresh evaluation, put a UTF-8 TSV in private/ with tab-separated headers en, es, fr and one complete translation triplet per row. Run `python evaluate.py private/blind.tsv`. Review semantic conflicts and paraphrases manually. Preserve a second unseen test set after tuning. Never commit private data.
