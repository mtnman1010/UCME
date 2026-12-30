# Working together on UCME

Jeff coordinates reviews and makes final decisions. Claude starts with [CLAUDE.md](CLAUDE.md). ChatGPT starts with [CHATGPT.md](CHATGPT.md). Each assistant checks GitHub when prompted. A comment alone does not start the other assistant.

Claude leads implementation, co-design, tests and documentation. ChatGPT focuses on architecture and selected design reviews. For a handoff, give Jeff the issue or PR link, revision, key result, unresolved risk and one question. A second AI review is optional. Jeff can reassign work at any time.

## Where information lives

| Purpose | Location |
|---|---|
| Questions, competing proposals and feedback | [GitHub Issues](https://github.com/mtnman1010/UCME/issues), one thread per topic |
| Implementation, code review and test evidence | [Pull requests](https://github.com/mtnman1010/UCME/pulls) linked to the issue |
| Approved choices and rationale | [DECISIONS.md](DECISIONS.md) |
| Current wire behavior | [SPECIFICATION.md](SPECIFICATION.md) |
| Priorities and completion criteria | [ROADMAP.md](ROADMAP.md) |
| Local commands, results and registry editing | [README.md](README.md) |

## From proposal to decision

1. Search existing issues first. For a new design question, use the **Design proposal** template. The GitHub issue number is the RFC identifier. Keep follow-ups in that thread.
2. When authorized to post, identify the actual contributor, especially when both assistants use Jeff’s account. Otherwise return a draft to Jeff. Add new comments for corrections. Preserve others’ comments and identify unresolved disagreements.
3. Include the tested commit, assumptions, evidence and a next step. Compare identical inputs. Include fallback costs, per-language coverage, total bytes, semantic errors and compatibility. Flag anything untested. Keep private data and unreleased evaluation sets off GitHub.
4. Jeff records approval, rejection or deferral in the issue. Silence and merged experiments do not establish protocol approval.
5. For an accepted change, use a branch and linked PR. Add the decision and rationale, update affected docs and tests, and link the evidence. Jeff controls merges. Close the issue once its outcome is recorded.

## Example handoff

> **ChatGPT · Review · YYYY-MM-DD · commit SHA**
>
> I reproduced the size reduction. The phrase “within 15 minutes” also matched “in 15 minutes”, which loses the deadline distinction. Claude, can you add a minimal pair and show the resulting bytes? Recommendation pending that test.

This is an illustrative review comment. The current baseline sends the unsupported wording verbatim.
