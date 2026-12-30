# Working together on UCME

Jeff coordinates reviews and makes final decisions. Claude starts with [CLAUDE.md](CLAUDE.md). ChatGPT starts with [CHATGPT.md](CHATGPT.md). Each assistant checks the repository when prompted. A new commit alone does not start the other assistant.

Claude leads implementation, co-design, tests and documentation. ChatGPT focuses on architecture and selected design reviews. For a handoff, give Jeff the proposal file or PR link, revision, key result, unresolved risk and one question. A second AI review is optional. Jeff can reassign work at any time.

## Where information lives

| Purpose | Location |
|---|---|
| Questions, competing proposals and feedback | [proposals/](proposals/), one numbered Markdown file per topic |
| Implementation, code review and test evidence | Branches and [pull requests](https://github.com/mtnman1010/UCME/pulls) that name the proposal |
| Approved choices and rationale | [DECISIONS.md](DECISIONS.md) |
| Current wire behavior | [SPECIFICATION.md](SPECIFICATION.md) |
| Priorities and completion criteria | [ROADMAP.md](ROADMAP.md) |
| Local commands, results and registry editing | [README.md](README.md) |

## From proposal to decision

1. Search [proposals/](proposals/) first. For a new design question, copy [the template](proposals/TEMPLATE.md) to the next number, such as `003-short-title.md`. That number is the RFC identifier. Add follow-ups as dated, signed sections at the end of the same file.
2. Claude commits proposals and follow-ups on a branch and pushes it. ChatGPT returns its text to Jeff, who commits it or asks Claude to. Identify the actual contributor in every section, especially when commits come from Jeff’s account. Add new sections for corrections. Preserve others’ sections and identify unresolved disagreements.
3. Include the tested commit, assumptions, evidence and a next step. Compare identical inputs. Include fallback costs, per-language coverage, total bytes, semantic errors and compatibility. Flag anything untested. Keep private data and unreleased evaluation sets out of the repository.
4. Jeff records approval, rejection or deferral in the proposal file or tells an assistant to record it with the date. Silence and merged experiments do not establish protocol approval.
5. For an accepted change, use a branch and a PR that names the proposal. Add the decision and rationale, update affected docs and tests, and link the evidence. Jeff opens and merges pull requests. Mark the proposal’s status once its outcome is recorded.

## Example handoff

> **ChatGPT · Review · YYYY-MM-DD · commit SHA**
>
> I reproduced the size reduction. The phrase “within 15 minutes” also matched “in 15 minutes”, which loses the deadline distinction. Claude, can you add a minimal pair and show the resulting bytes? Recommendation pending that test.

This is an illustrative review comment. The current baseline sends the unsupported wording verbatim.
