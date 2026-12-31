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

Concepts come from [concepts.py](concepts.py): 74 verbs, 171 nouns, 56 adjectives, 15 adverbs, 39 time expressions and 62 stock phrases after round 3. The senses intended for the round 3 additions are in [senses.md](senses.md). A concept's position in its list is its wire code, so lists are append-only.

`model.validate()` defines what is legal. Some combinations are excluded on purpose because they do not carry across languages safely, for example a negated "have to".

## Wire format

Bit-packed and not byte-aligned ([wire.py](wire.py)). Fields have fixed widths in this baseline:

- 2-bit version, then items, each followed by one "another item follows" bit.
- Trailing zero bytes are not sent. The decoder reads zeros past the end, and zero means "nothing more" in every optional field. The transport must supply the exact length and integrity.
- Three bits after the version hold the packet length in bytes, modulo 8. A packet cut or padded by 1 to 7 bytes fails to decode instead of decoding as something else. Before this, losing one byte turned "I am not safe" into "I am safe".
- A message is all meaning or all literal. A translated sentence is never shown beside an untranslated one it may depend on.
- Concepts use a prefix code by rank: 6 bits for the first 32, 10 bits for the next 256, 15 bits beyond.
- Defaults cost one bit: the subject is "I" in statements and "you" in questions unless stated.
- Numbers are exact: 5 bits up to 15, 9 bits up to 143, 18 bits beyond. Clock times keep hour, minute and whether the sender said am or pm.
- Names are spelled out as UTF-8 with a 5-bit length.
- Literal text carries its language and is coded character by character with [textmodel.py](textmodel.py): a per-language model built from the training text in `corpus/`, driving an arithmetic coder. Both devices hold the same training text. The model is static and never learns from messages, so every packet decodes on its own ([D-005](../DECISIONS.md)). Raw UTF-8 is used when that is shorter.

## Encoding without a human

`codec.pack(text, lang)` splits the text into sentences and, for each one:

1. [guards.py](guards.py) refuses sentences containing a listed ambiguous word, and stops common words from being read as names.
1. The language module looks for readings that account for every token. Unknown words, unsupported grammar and ambiguity all yield no reading.
2. Exactly one reading must remain.
3. That reading is rendered back and parsed again. It must come back identical.
4. Otherwise the sentence is sent as literal text.

So the failure mode is "not translated", not "mistranslated". The check proves the code is self-consistent. It does not prove the translation tables are right; those need fluent review.

## Language modules

Each language has `lex_<lang>.py` (words and forms) and `lang_<lang>.py` (`parse`, `render`, `CONJ`). Rendering is canonical: one fixed sentence per meaning. Parsing accepts that sentence plus common variants. Every module must render every legal item and parse its own rendering back to the identical item; `test_a3.py` checks this on 20,000 random meanings per language and checks that all languages produce the same bytes for the same meaning.

## Target scenario: LoRa mesh

Set by [D-005](../DECISIONS.md). UCME packets travel as the message body inside a mesh such as MeshCore or Meshtastic. What that implies:

- **Stateless.** The mesh is lossy and gives no delivery guarantee. Each packet decodes alone.
- **Repeaters need nothing.** They forward opaque bytes. Only endpoints hold UCME tables.
- **Three kinds of endpoint.** A phone or PC has room for megabytes of tables. A standalone ESP32 has a few megabytes of flash and a few hundred kilobytes of RAM. The current text model is built in memory from 200 KB of training text and would need a compact read-only form to run there.
- **Preset messages are the meaning code's natural use.** A preset is a fixed packet of 1–6 bytes that a small device can store and send without any model, and that every receiver renders in its own language.
- **Packet budgets.** Published limits, not verified against firmware here: MeshCore caps the payload at 184 bytes, with text encrypted in 16-byte AES blocks plus a 2-byte MAC; Meshtastic allows up to about 230 bytes after a 16-byte header, encrypted with AES-CTR. Both already encrypt, so UCME sits inside their encryption.
- **Blocks, not bytes, on MeshCore.** Ciphertext length is a multiple of 16 bytes, so savings count only when a message drops into a smaller number of blocks.
- **Tables must match.** Two devices with different concept tables or training text would misread each other. A packet needs a table version, and a device must refuse a version it does not hold.

Measured on the 401 real English messages at the current revision (after the round 6 safety changes, with Tatoeba text and word contexts in the English model):

| | UTF-8 | A3 |
|---|---:|---:|
| All messages | 23,333 bytes | 8,183 bytes (2.85:1) |
| Median message | 42 bytes | 16 bytes |
| 90th percentile | 116 | 38 |
| Longest | 468 | 160 |
| 16-byte blocks in total | 1,661 | 704 |
| Messages that fit one block | 66 | 216 |

With a 16-byte packet header on every message, total bytes on air fall by 51%. Airtime saved is less than the 2.85:1 payload ratio because headers are not compressed.

### Versions and presets

- A version fixes one table set, and endpoints do not negotiate ([D-007](../DECISIONS.md)). [tables.py](tables.py) fingerprints everything a receiver must hold. `test_a3.py` fails if the tables change without the fingerprint being re-recorded on purpose.
- [presets.txt](presets.txt) lists preset messages for devices without a keyboard. `python -X utf8 a3_presets.py` prints each preset's packet and its wording in three languages; `--c` prints a C array for firmware. A device stores only the bytes. The 87 presets take 282 bytes in all, 5 bytes at most, against 1,164 bytes as English text. [presets.md](presets.md) is the generated table.
- Round 6 added an emergency and status vocabulary (help, hurt, stuck, low battery, fire, police, body parts, SOS and similar; see [senses.md](senses.md)) and 34 presets that use it. "The water is low" was dropped as a preset: it is ambiguous in English between supply and river level, and had no safe Spanish or French wording.

### Deferred: user-configurable presets

Out of scope for now, by Jeff's call on December 30, 2026. Noted so it can be picked up later.

The idea is the Garmin inReach pattern: a person writes their own preset messages on a phone or PC and syncs them to the standalone device. UCME needs nothing new on the device for this. The phone or PC runs the normal encoder on whatever was typed and stores the resulting packet bytes and a label on the device, exactly as the fixed presets are stored. Text that encodes as meaning is reworded in each receiver's language; text that does not is sent as literal text in the language it was written in, so the configuration tool should show the author which presets will not be translated. Open points when this is taken up: the storage format and limit on the device, the sync path, and re-encoding stored presets when the table version changes.

### Device footprint of the text model

Set by [D-006](../DECISIONS.md): a standalone ESP32 must decode free text. [modelpack.py](modelpack.py) writes each language's model as one flat byte string that can sit in flash and be searched in place, with no table built in RAM. `test_a3.py` checks that it gives exactly the same bits as the in-memory model.

| English model | Packed size | Bits per character on real messages |
|---|---:|---:|
| Before Tatoeba: 1,500 training messages, 4-character context | 181 KB | 3.08 |
| Half the training text | 129 KB | 3.23 |
| A quarter of the training text | 88 KB | 3.38 |
| Current text, 3-character context | 65 KB | 3.11 |
| Current text, 2-character context | 18 KB | 3.36 |
| Current text, rare 4-character entries dropped | 116 KB | 3.16 |

The rows above are the AI-written corpus alone. The shipped English model now adds Tatoeba's CC0 sentences (see [corpus/SOURCES.md](corpus/SOURCES.md) and [proposal 007](../proposals/007-training-text-tatoeba-cc0.md)). It uses a 2-character context plus word contexts, which look back to the start of the current and previous word ([proposal 008](../proposals/008-word-and-character-predictor.md)): 363 KB packed, and 7.6% fewer bytes on the real messages than the 218 KB model before it. Spanish and French pack to 158 KB and 169 KB. Each doubling of training text grows the packed model by about 1.4 times and saves about 5%. A 3-character context costs 1% in compression for a third of the size. The table format is the simplest that works; a shared-prefix layout would be smaller.

Not yet done for devices: a C decoder, and a compact form of one language's renderer for meaning-coded messages.

## Design notes for later rounds

Jeff's pipeline is **lexicon → compression → encryption**. Nothing below is built yet.

**Co-designing the language with its coder.** General compressors such as deflate look for repeated byte strings, and a 5–15 byte message has none. The matching coder for a designed language is an arithmetic coder driven by a model of the language itself, shipped on both devices ([D-003](../DECISIONS.md)). Design choices that help it:

- Put fields that predict others first. The predicate comes before its arguments so that "bring" can make "water" cheap.
- Keep impossible combinations unencodable. Every legality rule in `model.py` is free compression.
- Keep the common case at zero bits: default subject, default tense, "nothing more follows".
- Rank concepts by how often they occur in their slot, not globally.
- Later, condition on the conversation: a reply to "Where are you?" and a name already mentioned should cost a few bits. Both ends must then stay in sync.

The probabilities must come from real messages encoded as meanings. Until coverage is much higher there is too little data to fit them honestly.

**Encryption comes last.** Good ciphertext looks random and cannot be compressed, so encryption wraps the finished packet. Points to plan for:

- Authenticated encryption adds a fixed cost per message, typically a 12–16 byte tag plus a nonce or counter. That can exceed a 5–11 byte A3 payload, so the choice of scheme and tag length is part of the size budget.
- The authentication tag also supplies the error detection A3 lacks.
- Packet length leaks information when content is this compact. "OK" and "I am at the hospital" have different sizes. Padding to a few fixed sizes hides that at a cost in bytes.
- Any shared conversation state used for compression must not weaken the encryption, and a lost message must not desynchronise both layers at once.

## Known limits of the baseline

- Coverage of natural text is low. The grammar handles one simple clause per sentence and a small vocabulary.
- Not represented: subordinate clauses, possessive `'s`, "him/her" as objects, time ranges, conditions, comparisons, "never/nobody/anymore", "let's", "who/which/how".
- Rendering is correct but stiff. English uses the simple present ("I go to the store") and puts adverbs last.
- Tone, emphasis, spelling and politeness beyond "please" are dropped by design.
- All translations are AI-written and unreviewed.
- No error detection. One flipped bit can change the meaning.
