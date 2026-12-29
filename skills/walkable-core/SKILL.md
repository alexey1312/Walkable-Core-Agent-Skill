---
name: walkable-core
description: >-
  Decides how to check app logic that must not fail, and coordinates the walkable-core
  skills: Reflex-style architecture (headless core, State / Action / Message, one update),
  a state explorer that walks the real reducer, and TLA+ / TLC models of protocols. Use
  when a developer asks for Shopify's Reflex architecture, a store, reducer or view model
  that an agent can drive without UI, model checking, state-space exploration, formal
  methods, or asks "can this happen?" about payments, deletes, sends, retries, double
  taps, cancelled requests, late answers, offline sync or app restarts, in Swift, Kotlin,
  TypeScript or any language. Also use to decide that none of this is needed. Not for the
  Python web framework named Reflex.
---

# Walkable core

A walkable core is app logic that a program can drive without a screen.
Then an agent can use it by hand (`ls`, `do`),
and a state explorer can visit all of its states.

```
             one function, no UI
   event ──► update(state, event) ──► new state + effects
                     ▲                       │
                     └── message: an answer ─┘

   agent:     ls / do         one path, chosen by hand
   explorer:  all events      all paths of ONE model, real code
   TLC:       a written model  paths BETWEEN devices, server, restarts
```

| Skill | Owns |
| --- | --- |
| `walkable-core-architecture` | The headless core, full or partial adoption, the introspection tree, the CLI |
| `walkable-core-explorer` | The walk over the real `update`: outcomes of effects, rules, goals, the shortest trace |
| `walkable-core-tla` | TLA+ models, TLC, and the way from a counterexample to a failing test |

## Select the tool

Start with the risk, not with the tool.
Read the code first, then use the first row that fits.

| The code | Use |
| --- | --- |
| A screen that shows data or changes a local setting | Usual tests. Say that a walk is not worth its cost |
| Money, a delete, a send, or two effects that can overlap, inside one model | The explorer. Treat it as required |
| Two devices, a server with its own state, a retry after a restart, a queue on the disk | TLA+ and TLC, then a test on the real code |
| Both: a risky screen and a protocol behind it | The explorer first. It runs real code and costs less |
| The logic is inside views, so no function can be called | `walkable-core-architecture` for that one screen, then the explorer |

A "no" is a useful answer.
A model that nobody maintains costs more than the bug it looked for.

## Workflow

1. **Read.** Find the state, the events, the effects and the place of each cancel.
   List what the server can know that the app does not.
2. **Name the harm in one sentence**, for example "the server has the order and the person does not know".
   This sentence becomes the rule. Ask when the correct behavior is a product decision.
3. **Select the tool** from the table, and say why.
4. **Run it** through the specialist skill. Do not change the application code yet.
5. **Check that the trace is reachable.** A walk shows that `update` permits a sequence.
   The interface can still block it, or open it for half a second.
   See `references/evidence.md`.
6. **Report** the trace, the evidence for each step and the proposed fix.
   A request to check is not a request to fix: change the code after the developer agrees.
7. After the fix, keep the trace as a usual test,
   run the walk again, and break the code on purpose (`scripts/mutation_check.py`).

## Report

```markdown
## <The harm, in one sentence>
- Trace: open A → confirm → server accepts → open B
- Runs on: the real `update` | a TLA+ model
- Reachable: shown in the app | possible in the code, not shown | blocked by <file:line>
- Searched: <n> states, complete | stopped at the limit
- Left out: <events, answers and data that the walk does not contain>
- Rules checked by mutation: <n caught> of <n>
- Not run: <each check that did not run, and why>
```

Never write "verified" or "proved" for the app.
`references/evidence.md` says what each result permits you to claim.
