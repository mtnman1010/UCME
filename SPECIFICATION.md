# UCME 0.2 experimental specification

This describes the current Python baseline. The exact frame IDs, ordered roles and language forms are in [registry.json](registry.json). Report discrepancies in [Issues](https://github.com/mtnman1010/UCME/issues) with a failing packet. Preserve existing meanings until Jeff approves a versioned change.

## Packet grammar

The input buffer is one complete message. Its enclosing transport supplies the length. Every field except the UTF-8 body occupies one octet. Codes below are hexadecimal.

| Profile | Layout | Constraints |
|---|---|---|
| A0 | A0, source language, original UTF-8 | 00 English, 01 Spanish, 02 French. Body must be nonempty and valid UTF-8. |
| A2 | A2, clause count, ordered clauses | Count 01–08. Each clause starts with a frame ID followed by exactly one value per declared role. |

Frames 80–93 bind participants, tense and sentence type. The registry’s roles array determines wire order regardless of word order. Place IDs are 01–1E, items 28–4F and time expressions 5A–68. Numeric roles use 02–FF with units supplied by the frame. Numeric values are interpreted only in numeric slots.

## Encoding and decoding

Accept nonempty text in one supported language. Use A2 only when each sentence has one exact interpretation, rendering the complete message reproduces the input, and A2 is smaller than A0. Otherwise use A0 for the whole message. Join rendered clauses with one space. A2 omits source language and requires matching tables. A0 preserves original text without translation.

Reject unknown profiles including A1, unknown IDs, mismatched roles, invalid counts, out-of-range values, truncated clauses and extra semantic bytes. Never guess a missing meaning. Profile negotiation, transport security and delivery are outside this codec.

## Test vectors

| Hex | Expected result |
|---|---|
| A2 02 80 01 0F 88 28 | I will meet you at the trailhead in 15 minutes. Please bring drinking water. |
| A0 00 4F 4B | English literal “OK” |
| A2 01 88 01 | Reject a place in an item slot |
| A2 01 80 01 | Reject missing delay |

Run `python benchmark.py` and `python verify.py` as documented in [README.md](README.md). Machine round trips cannot certify translated meaning.
