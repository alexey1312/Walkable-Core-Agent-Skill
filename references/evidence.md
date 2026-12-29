# What a result permits you to claim

| Result | You can say | You cannot say |
| --- | --- | --- |
| `ls` / `do` shows the state | This path works | Other paths work |
| The walk is complete, no violation | For these events, answers and data, `update` keeps these rules | The app has no such bug |
| The walk stopped at its limit | Nothing about the rules | "No problems found" |
| The walk gives a trace | `update` permits this sequence | A person can do it |
| TLC finds no error | The model keeps the rules for these constants | The code keeps them |
| TLC gives a counterexample | The model permits it | The code permits it, before a test shows it |
| A test on the real code fails | The bug is in the code | — |

## Is the trace reachable?

A trace has three levels. Say which one you reached.

1. **`update` permits it.** The walk or a unit test shows this.
2. **The core permits it.** The connected models and the real runtime do it with a fixture server.
   Name the caller of each message, with a file and a line.
3. **A person can do it.** Shown in the running app, in a simulator or in a browser.

Look for these openings before you write "the interface blocks it":

- A sheet or a dialog that a person can swipe away while the model refuses to close.
  The interface can close it and open it again, and the screen below accepts a tap between the two.
- A link, a notification, a shortcut, a voice command, a second window, the back button.
- A button that is disabled only after the next render. A fast double tap can pass before it.

When you try to reproduce it, do a control first: the same tap must work without the race.
Measure the time as well.
If the answer of the server came before your tap, the result does not show the race, although the final screen looks the same.
A failed attempt is "not reproduced", not "impossible".

## Break the rules on purpose

A rule that never fails can be wrong in a quiet way.
Change one condition of the code in a copy, and run the walk.

- Mutate each guard, each "no answer" branch, and the success itself.
- The walk must fail **with the trace that you expect**. A compile error is not a catch.
  Expect a text that only the violation prints.
  A traceback can print the source line of the test, so a text from that line also appears after a compile error.
- A mutant that survives has two causes: the rule is too weak, or the change does not matter.
  Find out which one. Do not delete the mutant.
- For TLA+, mutate the code and the model separately. TLC cannot notice a change of the code.

## Model and code

A TLA+ model drifts from the code without a message.
The explorer does not have this problem for `update`, but it has it for the list of the answers and the server in the harness.
In each report, list what is written by hand.
