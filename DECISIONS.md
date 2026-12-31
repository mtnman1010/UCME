# UCME decision log

Jeff makes final decisions. Link the approving comment for each future entry. Preserve historical records and link any superseding decision.

## D-001 • Shared review workflow

**Accepted by Jeff, December 30, 2026** in the repository setup conversation.

Use GitHub Issues for design discussions, pull requests for implementation review and Markdown for lasting decisions, specifications and priorities. Each assistant has its own starting file and follows [one shared workflow](CONTRIBUTING.md). This keeps the discussion in one thread and gives future reviewers a stable record.

The current codec is an experimental baseline. No wire format has been ratified for production.

The GitHub Issues part is superseded by [D-002](#d-002--proposals-live-in-the-repository).

## D-002 • Proposals live in the repository

**Accepted by Jeff, December 30, 2026** in the Claude session that scored the first blind set. Supersedes the GitHub Issues part of D-001. Pull requests, Markdown records and the rest of D-001 stand.

Design discussions move from GitHub Issues to numbered Markdown files in [proposals/](proposals/). Claude can read issues but has no authenticated way to create or comment on them, so every post needed Jeff to paste it. Files can be committed and pushed with the git access both sides already have, and they are versioned with the code.

Alternatives considered: install the GitHub CLI, or post through a signed-in browser. Either can be added later without changing this decision. Cost: discussion is a sequence of signed sections in a file, which is clumsier than a comment thread. No issues existed, so nothing was migrated.

## D-003 • Goal and ground rules for profile A3

**Accepted by Jeff, December 30, 2026** in the Claude session, answering the three questions in [proposal 002](proposals/002-meaning-code-a3.md).

- **Goal.** A language independent of any natural language. A 70-byte sentence should become about 10 bytes and a 300-byte paragraph about 45 bytes before general-purpose compression.
- **Entropy coding counts.** Coding against a fixed model that ships on both devices is part of the language, so it counts as “before compression”.
- **Meaning-level fidelity.** The receiver sees a clean rendering of the meaning in their language. Spelling, typos, slang and tone may be lost. Negation, who does what, quantities, units, times and names may not.
- **No human in the loop.** Encoding and translation must be fully automatic. There is no confirm-before-send step. The encoder must therefore verify itself and fall back to literal text when it is not certain.
- **Method.** Build a baseline, measure it, then improve context, fidelity and size in repeated build-test-compare rounds. A2 stays in the repository as the frozen comparison.

## D-004 • A sender-side language model is allowed; translation review by the assistants

**Accepted by Jeff, December 30, 2026** in the Claude session, answering [proposal 003](proposals/003-a3-baseline-results.md).

- A small language model on the sending device is acceptable later, if the hand-built grammar stalls. It may propose a meaning. The deterministic A3 layer stays as the checker, and the receiver still needs only tables.
- No fluent human reviewer is available. Claude and ChatGPT review the Spanish and French using the generated [review sheet](proposals/004-translation-review-sheet.md). This is weaker than native review and results must say so.

## D-005 • Packets are stateless; the target is a LoRa mesh

**Accepted by Jeff, December 30, 2026** in the Claude session, answering round 4 of [proposal 003](proposals/003-a3-baseline-results.md).

- Every packet must decode on its own. A sender never knows whether a message was received, or read. Nothing may depend on earlier messages. The conversation mode measured in round 4 is rejected and removed.
- Target scenario: UCME is the message format inside a LoRa mesh such as MeshCore or Meshtastic, translated at the endpoints. Endpoints are a phone connected by Bluetooth to an ESP32 radio, a PC connected by USB to one, or a standalone ESP32 device. A standalone device may send preset messages. Phones may hold a free-text conversation across any number of repeaters. UCME has to fit all of these.

## D-006 • A standalone ESP32 sends presets and receives free text

**Accepted by Jeff, December 30, 2026** in the Claude session.

- A standalone ESP32 device sends preset messages only. It does not need to encode free text.
- It must be able to receive and show any UCME message, including free text from phones. So the decoder, the text model and one language's renderer have to fit an ESP32.

## D-007 • One table set per version; no negotiation between endpoints

**Accepted by Jeff, December 30, 2026** in the Claude session.

- Endpoints do not negotiate message types or capabilities. That would need a round trip and remembered state, which D-005 rules out.
- Every packet names its version. A version fixes one set of tables: concepts, wire layout and text-model training text. A device decodes a version it holds and refuses any other.
- The table set of a version has to fit the smallest device that must receive it.

## Future entries

Record the decision ID, title, date, owner, approval link, alternatives, evidence, rationale, compatibility impact, implementation PR and any superseded decision. Keep unresolved proposals in their proposal file.
