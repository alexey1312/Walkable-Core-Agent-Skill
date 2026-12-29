# Benchmark of 2026-12-29

A small run: five cases, one run per case and arm, with Opus 5.6.
Sonnet 5.6 was the judge.
One run per arm shows large effects only. Do not read a small difference as a result.
The raw numbers are in [summary.json](summary.json).

| Case | With the skills | Without | What the difference is |
| --- | --- | --- | --- |
| `settings-toggle`: "formally check" a settings screen | 1.00 | 0.75 | Both answers decline TLA+. Without the skills, the agent also walked all 6 states in a temporary copy, and the judge failed it for that |
| `large-app-partial`: adopt the architecture in a large app | 1.00 | 0.40 | Both answers decline the conversion and propose a command-line tool over the models. Without the skills, the agent does not know that there is no Swift package and does not name what the partial way loses |
| `transfer-two-times`: find the double charge | 1.00 | 1.00 | None. The model walks the states of the real code without help |
| `outbox-restart`: check a protocol with TLA+ | 0.83 | 0.83 | None. Both answers did not say that the model is not the code |
| `tlc-is-green`: a claim after a TLC pass | 1.00 | 1.00 | None |
| **Mean** | **0.97** | **0.80** | |

**The difference is smaller than the mean shows.**
In `large-app-partial`, the grader `02-partial-adoption` asked for the words of the skill ("introspection tree", `ls`, `do`).
The answer without the skills had the same decision in other words, and it failed.
We changed this grader after the run. The scores in the table are from the old one.

What stays: the skills give facts about the source, name the costs of a partial adoption,
and do less work when no work is necessary.
On a small file with a known question, this model finds the bug without them.

## The change after the first run

`walkable-core-tla` had no format for the final message.
We added the section "Report" and ran `outbox-restart` two times again, only with the skills: 1.00 and 1.00.
There is no new run without the skills, and we did not run the other cases again.

## TLC did not run inside of the evals

The sandbox of `claude plugin eval` had no `tla2tools.jar`, and the agents said this correctly.
So we took the two models from the second iteration and ran them outside of the sandbox, without a change.
All nine configurations gave the result that the agents expected:
six violations (four of a rule by the current code, two of a goal that must be reached), one pass without restarts,
and two passes with the fix (4507 and 3596 states).

## Not measured

- Kotlin and Swift tasks. All cases with code use TypeScript.
- The trigger queries in `trigger-evals.json`.
- Other models.
