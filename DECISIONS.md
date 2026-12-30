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

## Future entries

Record the decision ID, title, date, owner, approval link, alternatives, evidence, rationale, compatibility impact, implementation PR and any superseded decision. Keep unresolved proposals in their proposal file.
