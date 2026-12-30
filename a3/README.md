# UCME profile A3 • experimental meaning code

A3 sends what a message means, not its words. The receiver's device writes the sentence again in its own language. It follows [proposal 002](../proposals/002-meaning-code-a3.md) and the ground rules in [D-003](../DECISIONS.md). A2 remains in the repository as the frozen comparison. Nothing here is ratified.

## Run

Python 3.10+, standard library only, from the repository root.

```sh
python test_a3.py                 # all tests, every language that is present
python test_a3.py es --n 2000     # quick loop for one language
python a3_eval.py challenge.tsv   # bytes and coverage against A2 and a dictionary deflate
python a3_eval.py private/blind.tsv --misses   # also list what was sent as literal text
```

```python
from a3 import codec
packet = codec.pack("I will meet you at the trailhead in 15 minutes. Please bring water.", "en")
codec.unpack(packet, "es")
```

## How a message is represented

A message is a list of items ([model.py](model.py)):

| Item | Meaning |
|---|---|
| Clause | One predicate with its participants: speech act (statement, yes/no question, where/when/what question, request), tense, negation, optional modal, subject, object, up to two prepositional phrases, one time, up to two adverbs, optional connector |
| Interjection | A stock phrase such as OK, thanks, see you later |
| Emoji | One emoji from a shared table |
| Literal | Source-language text that could not be encoded as meaning. It is delivered untranslated |

Concepts come from [concepts.py](concepts.py): 46 verbs, 121 nouns, 36 adjectives, 10 adverbs, 27 time expressions and 16 interjections in this baseline. A concept's position in its list is its wire code, so lists are append-only.

`model.validate()` defines what is legal. Some combinations are excluded on purpose because they do not carry across languages safely, for example a negated "have to".

## Wire format

Bit-packed and not byte-aligned ([wire.py](wire.py)). Fields have fixed widths in this baseline:

- 2-bit version, then items, each followed by one "another item follows" bit.
- Trailing zero bytes are not sent. The decoder reads zeros past the end, and zero means "nothing more" in every optional field. The transport must supply the exact length and integrity.
- Concepts use a prefix code by rank: 6 bits for the first 32, 10 bits for the next 256, 15 bits beyond.
- Defaults cost one bit: the subject is "I" in statements and "you" in questions unless stated.
- Numbers are exact: 5 bits up to 15, 9 bits up to 143, 18 bits beyond. Clock times keep hour, minute and whether the sender said am or pm.
- Names are spelled out as UTF-8 with a 5-bit length.
- Literal text carries its language and is deflated against a small shared dictionary when that is shorter.

## Encoding without a human

`codec.pack(text, lang)` splits the text into sentences and, for each one:

1. [guards.py](guards.py) refuses sentences containing a listed ambiguous word, and stops common words from being read as names.
1. The language module looks for readings that account for every token. Unknown words, unsupported grammar and ambiguity all yield no reading.
2. Exactly one reading must remain.
3. That reading is rendered back and parsed again. It must come back identical.
4. Otherwise the sentence is sent as literal text.

So the failure mode is "not translated", not "mistranslated". The check proves the code is self-consistent. It does not prove the translation tables are right; those need fluent review.

## Language modules

Each language has `lex_<lang>.py` (words and forms) and `lang_<lang>.py` (`parse`, `render`, `CONJ`, `zdict`). Rendering is canonical: one fixed sentence per meaning. Parsing accepts that sentence plus common variants. Every module must render every legal item and parse its own rendering back to the identical item; `test_a3.py` checks this on 20,000 random meanings per language and checks that all languages produce the same bytes for the same meaning.

## Known limits of the baseline

- Coverage of natural text is low. The grammar handles one simple clause per sentence and a small vocabulary.
- Not represented: subordinate clauses, possessive `'s`, "him/her" as objects, time ranges, conditions, comparisons, "never/nobody/anymore", "let's", "who/which/how".
- Rendering is correct but stiff. English uses the simple present ("I go to the store") and puts adverbs last.
- Tone, emphasis, spelling and politeness beyond "please" are dropped by design.
- All translations are AI-written and unreviewed.
- No error detection. One flipped bit can change the meaning.
