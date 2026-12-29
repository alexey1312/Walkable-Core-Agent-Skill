---
name: walkable-core-explorer
description: >-
  Walks every reachable state of a real reducer, store or view model: applies all possible
  events and all outcomes of each effect (success, refusal, no connection, late answer
  after a cancel), checks rules in each state and returns the shortest sequence of events
  to a violation. Use when a developer asks to find race conditions, impossible states,
  double submits, lost or duplicated orders, payments, deletes or messages, stuck
  loading states, or asks "can the user ever get into X?" for one model in Swift, Kotlin,
  TypeScript or a similar language, and when a reducer that pays, deletes or sends
  changes. Includes working walkers and mutation checks. For protocols between devices,
  servers and restarts use walkable-core-tla.
---

# Walkable core: explorer

The explorer calls the real `update`. It is not a second model of the screen,
so a change of the code changes the result.
Only the outside is written by hand: the server and the answers of the effects.

```
 start ─► queue ─► take the nearest state ─► try each event and each answer
            ▲                                          │
            └── new state ◄── rules hold? ◄── real update(state, event)
                                  │ no
                                  ▼
                       shortest sequence of events
```

It is a breadth-first search, so the first violation has the shortest trace.

## Start from a working example

`examples/` has the same screen, the same bug and the same trace in three languages.

| Language | Copy into the tests | Read for the pattern | Run |
| --- | --- | --- | --- |
| Swift | `examples/swift/Sources/Checkout/Walker.swift` | `World.swift` | `swift test` |
| Kotlin | `examples/kotlin/Walker.kt` | `World.kt` | `./run.sh test` |
| TypeScript | `examples/typescript/walker.ts` | `world.ts` | `node --test` |

The buggy version gives `open A → confirm → server accepts → open B`: the server has order A, and nobody knows.
For a different language, write the walker again. It has about 60 lines.
Put it in the test target. It needs no library.

## Workflow

1. **Find the function.** It must be callable with a state and an event, without a screen.
   If it is a method, call it on a real object with a fixture service.
   If the logic is in a view, stop and use `walkable-core-architecture` for this screen.
2. **Write the world**: the real state, plus what the app cannot know.
   For each write, keep `isAccepted` (the server has it) and `isHeard` (the app still waits).
   Keep them apart, because a cancel changes only the second one.
3. **List the moves**: each action, each message from outside, each answer.
   `references/harness.md` has the table of answers. Do not leave out an event because "the button is disabled":
   first walk with it, then check the interface.
4. **Make the data tiny.** Two items, one printer, one retry.
   Two items are necessary to see a mix-up. Three seldom show more.
5. **Write the rules** from the harm, and **the goals** from the success.
   A goal is a state that the walk must reach. A screen that does nothing keeps each rule.
6. **Run.** Read `isComplete`. A walk that stopped at the limit found nothing, and it proves nothing.
7. **Read the trace against the code.** Is each step possible? See `references/evidence.md`.
8. **Break the code on purpose** with `scripts/mutation_check.py`. A rule that no mutant breaks is decoration.

```bash
python3 scripts/mutation_check.py --root <project> mutants.json -- <test command>
```

The script works on a copy and does not change the project.
Each example has a `mutants.json`. Set `expect` to a part of the trace,
because a mutant that does not compile also makes the command fail.

## After a violation

- Report first. Change the application code only after the developer agrees.
- Write the trace as a usual test on the real code, and see it fail before the fix.
- Fix the entry, not the symptom: the guard belongs in `update`, where each caller passes.
- Run the walk again. A fix can move the bug to the next sequence.

## Limits

The walk sees one model. It does not see threads, the runtime that delivers the messages,
the interface, or a server that behaves in a way that you did not list.
Say this in the report. For two devices, a restart or a queue on the disk, use `walkable-core-tla`.
