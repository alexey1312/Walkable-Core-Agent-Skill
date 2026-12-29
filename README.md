<p align="center">
  <img src="assets/banner.svg" alt="Walkable Core Agent Skills: drive the logic without a UI, walk every state, get the shortest way to the bug" width="100%">
</p>

# Walkable Core Agent Skills

[![Validate](https://github.com/alexey1312/Walkable-Core-Agent-Skill/actions/workflows/validate.yml/badge.svg)](https://github.com/alexey1312/Walkable-Core-Agent-Skill/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Four coordinated Agent Skills for app logic that must not fail.**
An agent moves the logic into a core without a UI,
walks every state of the real `update` function,
and checks the protocols between devices and servers with TLA+ and TLC.
They work in each AI coding tool that supports the [Agent Skills open format](https://agentskills.io/home).

The architecture follows Shopify's article about
[Reflex](https://shopify.engineering/reflex).
These skills have no relation to Shopify or to the Python web framework [Reflex](https://reflex.dev).

**Website:** <https://blog.kakoulin.com/apps/walkable-core-agent-skills>

## The bug that the examples find

A person sends order A. The server accepts it.
Before the answer arrives, a link opens order B.
The screen resets and cancels the request.
A cancel ends the wait, not the work: the server has order A, and nobody knows.

```
$ node world.ts buggy
{"states":15,"complete":false,"rule":"no order is lost",
 "trace":["open A","confirm","server accepts","open B"]}

$ node world.ts fixed
{"states":12,"complete":true,"rule":null,"trace":[]}
```

Swift, Kotlin, TypeScript and TLC give the same trace and the same numbers of states.
CI compares them on each change.

## The skills

| Skill | What it does |
| --- | --- |
| [`walkable-core`](skills/walkable-core/SKILL.md) | Orchestrator: selects the tool from the risk, says "not needed" when this is the answer, and owns the report |
| [`walkable-core-architecture`](skills/walkable-core-architecture/SKILL.md) | Headless core, State / Action / Message, one `update`, navigation in the core, the introspection tree and the CLI. Full, partial or no adoption |
| [`walkable-core-explorer`](skills/walkable-core-explorer/SKILL.md) | Walks the real `update` with all events and all outcomes of each effect. Returns the shortest trace to a broken rule |
| [`walkable-core-tla`](skills/walkable-core-tla/SKILL.md) | Writes the model, runs TLC, reads the counterexample and turns it into a failing test on the real code |

Start with `walkable-core`. Call a specialist directly for a focused question.
Each skill has its own copy of the shared files, so you can install only one.

## When to use what

| The code | Use |
| --- | --- |
| Shows data or changes a local setting | Usual tests |
| Pays, deletes, sends, or has effects that overlap, inside one model | The explorer |
| Two devices, a server, a restart, a queue on the disk | TLA+ and TLC, then a test on the real code |

**What you can ask:**

- `Can a customer be charged two times in CheckoutStore? Find the shortest way.`
- `We want agents to drive our app without a simulator. Where do we start?`
- `Check with TLA+ that our offline queue cannot send a message two times.`
- `TLC reports a violation. What does it mean for our code?`
- `Is any of this worth it for this screen?`

## What the results mean

TLC does not read the application code. The explorer runs the real `update`,
but the server and the answers in its world are written by hand.
So the skills keep these results apart:

- `update` permits the sequence, the core permits it, or a person did it in the running app.
- The search is complete, or it stopped at a limit. The second one is not a pass.
- Each rule must fail when the code is broken on purpose (`mutation_check.py`).
- Each model must reach its goals. An app that does nothing keeps each rule.

The full table is in [references/evidence.md](references/evidence.md).

## Install

### skills.sh

```bash
npx skills add https://github.com/alexey1312/Walkable-Core-Agent-Skill
```

One skill only:

```bash
npx skills add https://github.com/alexey1312/Walkable-Core-Agent-Skill --skill walkable-core-explorer
```

### Claude Code plugin

```bash
/plugin marketplace add alexey1312/Walkable-Core-Agent-Skill
```

```bash
/plugin install walkable-core-skills@walkable-core-skills
```

### Codex, Cursor and other tools

The repository has `agents/openai.yaml` and `.cursor-plugin/plugin.json`.
You can also copy the folders under `skills/` to the skills directory of your tool:
[Codex](https://developers.openai.com/codex/skills/#where-to-save-skills),
[Claude](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview),
[Cursor](https://cursor.com/docs/context/skills#enabling-skills).

### pi

```bash
pi install https://github.com/alexey1312/Walkable-Core-Agent-Skill
```

## Scripts

| Script | What it does | Changes |
| --- | --- | --- |
| `scripts/run_tlc.py` | Runs TLC and gives the result and the trace as JSON | Nothing in the project. Downloads the jar only with `--download`, and checks its digest |
| `scripts/mutation_check.py` | Breaks a copy of the code and checks that your test command notices it | Nothing in the project |

They need Python 3.9 or later and no package.
TLC needs Java 11 or later. The walkers need no library.

## Structure

```text
skills/
  walkable-core/                 Selection, workflow, report
  walkable-core-architecture/    + references/introspection.md, platforms/
  walkable-core-explorer/        + references/harness.md, platforms/, examples/{swift,kotlin,typescript}
  walkable-core-tla/             + references/tla-guide.md, trace-to-test.md, examples/*.tla
    evals/                       Cases for `claude plugin eval`, and trigger queries
references/                      Canonical shared references
scripts/                         Canonical scripts, sync, packaging, staging of the evals
tests/                           Scripts, manifests, and the comparison of all examples
benchmarks/                      Results with and without the skills
```

## Sources

- [Reflex: an architecture for building mobile apps with agents](https://shopify.engineering/reflex) — Shopify Engineering
- [Trying Formal Methods in an iOS App With TLA+](https://samwize.com/2026/12/25/formal-methods-for-ios-with-tla-plus/) — samwize
- [ADR 0007 of Reachy Mini for Swift](https://github.com/alexey1312/reachy-mini-swift/blob/main/docs/adr/0007-introspection-tree.md) — a partial adoption with its costs
- [TLA+ tools](https://github.com/tlaplus/tlaplus)

What comes from a source and what is our own work: [references/sources.md](references/sources.md).

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md).
A new platform needs a small example with the same bug and the same trace.

## About the author

Created by [Aleksei Kakoulin](https://github.com/alexey1312).

## License

MIT. See [LICENSE](LICENSE).
