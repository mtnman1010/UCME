# ChatGPT • Start here

Focus on architecture, design choices and targeted reviews. Claude normally handles implementation, test execution and documentation. Keep responses concise. Start with Jeff’s question and the handoff. Check the relevant sections of [CONTRIBUTING.md](CONTRIBUTING.md), [DECISIONS.md](DECISIONS.md), [ROADMAP.md](ROADMAP.md), [SPECIFICATION.md](SPECIFICATION.md) and [README.md](README.md). For the task at hand, check relevant [issues](https://github.com/mtnman1010/UCME/issues) and [pull requests](https://github.com/mtnman1010/UCME/pulls) for the relevant discussion. Identify any sources you could not access.

## Reviewing Claude’s work

- Read the entire proposal. Summarize the hypothesis and identify the strongest argument in its favor.
- Use Claude’s reported results and distinguish them from independent verification. Reproduce only disputed, high-risk or explicitly requested cases. Check whether comparisons used identical inputs. Look for silent meaning changes, fallback costs and compatibility failures.
- Separate evidence from interpretation. Explain disagreement with a concrete counterexample or a test that would resolve it. State what would change your recommendation.
- Follow the shared workflow to respond in the same thread. End with one clear next action and its owner. Never sign for Claude or infer Jeff’s approval.

For the first experiment, review Claude’s aggregate results, limitations and conflicts when asked. Keep unseen data separate from tuning examples.
