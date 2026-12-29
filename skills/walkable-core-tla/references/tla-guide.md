# TLA+ for app protocols

## Shape of a model

| Part | Content |
| --- | --- |
| `CONSTANTS` | The limits (`MaxRestarts`) and a switch between the current code and the fix |
| `VARIABLES` | The memory of each device, the disk, the network, the server. Keep them apart |
| `Init` | One start state |
| One operator for each action | One step that nothing can interrupt |
| `Next` | All actions with `\/` between them |
| Invariants | The rules and the goals |

One action is one moment.
If the code reads, waits and then writes, these are two actions.
A model that joins them hides the bug that you look for.

## Patterns

**A network that loses, delays and repeats.**
Keep a set of messages. To receive, take any element, so the order is free.
To lose a message, never take it, so no action is necessary. To repeat it, do not remove it.

**A restart.** Set the variables of the memory to their start values. Leave the disk, the network and the server.
Ask for each value: where is it saved, and before or after the send?

**A timeout.** The app stops to wait. The message stays in the network and can still arrive.

**A clock.** Do not count seconds. "The timeout can occur at any moment" covers all durations.

## Traps

- **`UNCHANGED`.** Each action must give a value to each variable. TLC stops with an error when one is missing.
- **Deadlock.** TLC reports a state without a next step as an error.
  When the end is correct, add an action `Finished` that changes nothing. `-deadlock` hides the real ones too.
- **Infinite states.** A counter without a limit never ends. Put the limit in the guard of the action,
  and say it in the report: "for at most 2 restarts".
- **An assumption in a guard.** `phase = "idle"` in an action says that the code checks this. Find the line.
  A disabled button is not a line of the core.
- **Only safety.** An invariant says that a bad thing does not happen.
  "The order arrives in the end" is a temporal property and needs fairness (`WF_vars`). Add it only when the question needs it.
- **Names in the trace.** For `\E k \in network : ServerAccepts(k)`, TLC names the step `Next`,
  because the set changes. `run_tlc.py` reads the name from the source line. Write one action on one line of `Next`.
- **Several workers.** With `-workers auto`, the trace can differ between runs. The script uses one worker.

## Configuration

```
SPECIFICATION Spec
CONSTANTS
    SavesKey = FALSE
    MaxRestarts = 2
INVARIANT OneOrder
```

Use one `.cfg` file for each question: current code, fix, each goal.
