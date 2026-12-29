# From a counterexample to a failing test

1. **Write each step as a line of the test.** Use the map at the top of the model.

   | Step of the trace | Line of the test |
   | --- | --- |
   | `Confirm` | Send the action to the real model |
   | `ServerAccepts(k)` | The fixture server saves the order and holds the answer |
   | `Restart` | Make a new model with the same disk fixture and an empty memory |
   | `Confirm` | Send the action to the new model |
   | `ServerAccepts(k)` | The fixture server saves again |

2. **Hold the answer, do not sleep.** The fixture stops at a gate that the test opens.
   A test with a sleep fails on a slow machine and not on the bug.
3. **Check the harm, not the state of the model**: the number of orders on the server is 1.
4. **See it fail for the correct reason.** The message must show two orders.
   A test that fails because of a missing fixture shows nothing.
5. If the test passes, the model and the code differ. Find the difference and repair the model.
   Report this too: it is a normal result, and it is not a bug of the app.
6. Fix the code. Then change the model in the same way, and run TLC again.

Keep the name of the rule in the name of the test, so that a reader finds the model.
