# Write the harness

## Answers of an opaque effect

An effect is usually a closure, so a test cannot look into it.
It sees the identifier, and that is enough. List the possible answers for each identifier.

| Answer | When it is possible | What often goes wrong |
| --- | --- | --- |
| Success | The server accepted | The screen is already about a different item |
| Refusal | The server did not accept | — |
| No answer | Always, also after the server accepted | The app shows it as a refusal, and the person sends again |
| Late answer after a cancel | The runtime can deliver it. Read the runtime | The answer changes a different item |
| No answer at all | The effect is cancelled, or the process stops | The loading state stays forever |
| An error of a proxy (502, 504) | After the server accepted, when a proxy is in front of it | The app reads it as a refusal |

Make "server accepts" its own move. If acceptance and answer are one move,
the walk cannot stand between them, and most bugs of this kind are exactly there.

An answer must agree with the server.
"Refused" after "accepted" gives a trace that cannot happen, and you lose the trust of the reader.

## Read the runtime once

Answer these questions from the code, with a line number for each:

- Does a new effect with the same identifier cancel the old one?
- Can a cancelled effect still deliver a message?
- What happens to a message for a closed model?
- Who sends the messages that are not answers: a link, a different screen, a notification?

When the effects have no identifier, note them from the event in the harness.
This list is written by hand, so say that it can differ from the code.

## Equal states

The walk ends only when equal states compare as equal.

- Leave out a value that always grows: a time, a random identifier, a counter for animation.
  Set it to a constant in the key, and write down that you did.
- Compare the full state otherwise. A field that is missing in the key hides states without a message.
- Do not use a hash alone as the key. Two states with one hash become one state.

## Rules

Write a rule about the outside, not about a flag of the screen.

| Weak | Strong |
| --- | --- |
| `isSending` is false after an answer | No order that the server has is unknown to the person |
| The button is disabled during a send | At most one request waits for an answer |
| The error is empty after a success | An answer changes only the item that it belongs to |

A rule about a moment needs a memory in the world.
In the examples, `isSilent` becomes true when an answer hides an accepted order, and it never becomes false again.

## Too many states

1. Remove values of the data, not events.
2. Split: one walk for the write, one walk for the form.
3. Limit the number of writes in one trace, and say the limit in the report.
4. Do not raise the limit as the first step. A walk of a minute does not run on each change.

Typical size: the example has 12 states. A real form with a send has some hundreds.
