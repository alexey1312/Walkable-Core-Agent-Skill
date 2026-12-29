---
name: walkable-core-tla
description: >-
  Writes TLA+ specifications and .cfg files, runs the TLC model checker, reads the
  counterexample and turns it into a failing test on the real code. Use for protocols that
  one reducer cannot show: two devices and a server, offline queues, sync and conflict
  rules, retries with idempotency keys, app restarts and crashes, leases, webhooks that
  arrive twice or out of order. Use whenever a developer mentions TLA+, TLC, PlusCal,
  model checking or formal methods for an app or a backend, has a .tla file or a TLC
  error trace, or asks whether a sync or retry protocol can lose or duplicate data. For
  one screen or one store use walkable-core-explorer.
---

# Walkable core: TLA+ and TLC

TLC visits all states of a **model**. It does not read the application code.
You can delete the app, and TLC still reports no error.
So the work is not finished at the result of TLC. It is finished at a test on the real code.

```
 read the code ─► model + map ─► TLC ─► counterexample ─► reachable? ─► failing test ─► fix
                      ▲                                                                │
                      └──────────────── change the model too ◄─────────────────────────┘
```

Use it when the state is in more than one place: a second device, a server, a disk that survives a restart.
For one model, `walkable-core-explorer` is better, because it runs the real code.

## Run TLC

```bash
python3 scripts/run_tlc.py examples/Outbox.tla --format text
```

The script needs Java 11 or later and `tla2tools.jar`.
It looks in `TLA2TOOLS_JAR` and then in `~/.cache/tla2tools/`.
When the jar is missing, ask the developer, then add `--download`.
The script checks the digest of the download. It runs in a temporary copy, so no file of TLC stays in the project.

Exit code 0 is no violation, 1 is a violation, 2 is no result. Never read 2 as a pass.
If TLC cannot run here, give the model and say that it did not run.

## Workflow

1. **Read the code first.** List each write to the shared state, also from links, notifications and the start of the app.
2. **Write the map** at the top of the model: action → file and function.
   An action without code is an assumption about the outside. Mark it.
3. **Write the model.** Start from `examples/Outbox.tla`. `references/tla-guide.md` has the patterns and the traps.
   Model the current code, with its bug. Put the fix behind a constant, so one file gives both results.
4. **Write the rule and the goals.** Check a goal as an invariant that must fail:
   `--expect-violation`. A model where nothing happens keeps each rule.
5. **Run with tiny constants**: two devices, one item, one or two restarts.
6. **Read the counterexample against the code.** Can each step happen? If not, repair the model, not the rule.
7. **Write the failing test** on the real code: `references/trace-to-test.md`.
8. **Fix the code, then the model.** Run both.
   Then undo the fix in a copy of the code: the test must fail. TLC does not notice it, and that is normal.

Do not change the application code before the developer agrees with the fix.

## Report

A reader who sees "checked with TLA+" thinks that the code is correct. Prevent this in the final message:

- **What ran**: TLC, a walk or test on the real code, or only a reading. Name each one separately.
- **The model is not the code**: say in one sentence that TLC checks the model, and that the two can differ.
  Say it also when TLC did not run, because the model stays in the project.
- **The trace** in the words of the application, and the test on the real code that shows it.
- **The limits**: the constants, and the assumptions about the server and the disk.

## Examples

| Model | Shows | Result |
| --- | --- | --- |
| `Checkout.tla` | The bug of the code examples in `walkable-core-explorer`, as a model | The same four steps, 15 states; fixed: 12 states |
| `Outbox.tla` | A restart between the send and the answer. The key is only in the memory | Two orders in five steps, 36 states; key on the disk: no violation, 82 states |

`Checkout.tla` exists to compare the two methods. In a project, one of them is enough.
`Outbox.tla` is a model only. No application code belongs to it.

## Keep it or delete it

A model that stays in the project needs an owner.
Put it next to the code, with the map, and let CI remind the reviewer when a mapped file changes.
CI can run TLC again, but it cannot see that the model and the code differ.
When nobody will maintain the model, keep the test and delete the model. This is a good result.
