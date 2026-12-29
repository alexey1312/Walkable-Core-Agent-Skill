---
name: walkable-core-architecture
description: >-
  Designs or reviews app logic in the style of Shopify's Reflex: a core with no UI import,
  State / Action / Message with one update function, services through the constructor,
  navigation as core state, an introspection tree and a small CLI (ls, do) that lets an
  agent drive the app without a simulator or a browser. Use when a developer wants to
  adopt Reflex, move logic out of SwiftUI, Compose or React views, make a screen testable
  headlessly, add an introspection node or an agent-facing CLI, or decide between a full
  and a partial adoption for an existing app. Covers Swift, Kotlin and TypeScript. Not for
  the Python web framework named Reflex, and not for visual design.
---

# Walkable core: architecture

Reflex is a discipline, not a library.
Shopify published an article and no package (`references/sources.md`).
Do not add a dependency or look for one. Write the small base in the project.

## The seven rules

1. **The core imports no UI framework.**
   It is a separate module, so the compiler enforces the rule.
   It builds and runs its tests on a developer machine, without a device.
2. **One screen has one model** with three types.
   `State` is what the screen shows.
   `Action` is what a person does.
   `Message` is what the app receives: an answer, a timer, a link.
   Keep the two apart: a view can send only an `Action`.
3. **One function changes the state.**
   `update(state, event)` returns the new state and the effects.
   It is synchronous. It reads no clock, no random source, no storage and no global.
   Those values arrive in an event or through the constructor.
4. **Effects are values with an identifier.**
   `update` describes the work, and the runtime does it.
   The identifier is what a cancel, a test and the explorer can see.
5. **Services enter through the constructor** as interfaces that the core declares.
   The app gives the real one. The CLI and the tests give a fixture.
6. **Navigation is state of the core**: the tab, the stack, the sheet, the link from outside.
   Without this, a tool can drive a screen but cannot reach it.
7. **Each screen has an introspection node**: `name`, `state`, `actions`, `child`.
   See `references/introspection.md`.

Platform details: `references/platforms/swift.md`, `kotlin.md`, `typescript.md`. Read only the one you need.

## Rules for effects that send, pay or delete

The article does not describe cancellation, so decide it yourself.
These rules prevent the most frequent bugs of this architecture:

- **A cancel ends the wait, not the work.**
  The server can have the order already.
  Never cancel a write as part of "reset the screen".
- **"No answer" is a third result.** It is not a refusal.
  The state needs a value for "the server can have it", and the person must see it.
- **Each entry to a model needs the guard**, not only the buttons.
  A guard on `Action` does not protect from a `Message` such as "open this item".
- **Drop the answer of a replaced effect** in the runtime,
  with a serial number for each run and not with the identifier alone.
- Give a write a key that the server knows (an idempotency key). Save it before the send.
  `walkable-core-tla` has a model of the reason.

## Full, partial or nothing

Measure before you propose: count the models, the views with their own navigation,
the platforms and the kinds of input. Then compare.

| Situation | Proposal |
| --- | --- |
| New app, or a rewrite, and agents write most of the code | Full |
| Two native apps that must behave in the same way | Full: one behavior test file can drive both |
| Large app that works, with one platform and models already outside of the views | Partial: the introspection tree over the existing models, no reducers |
| One risky flow in an old app | Partial: `update` for this flow only |
| Input is a stream (10 Hz state, video, a controller) | Keep the stream outside. Send a message only for a change that a person can see |
| Small tool, a page of text, a prototype | Nothing |

A public example of the partial way:
the Reachy Mini app took only the tree and wrote down the price
([ADR 0007](https://github.com/alexey1312/reachy-mini-swift/blob/main/docs/adr/0007-introspection-tree.md)).
A move to reducers meant 46 models and their tests, and the prize, parity with a second platform, did not exist there.

Say what the partial way does not give.
Without one `update`, an agent can still drive the app, but the explorer has nothing to walk.

## Workflow for one screen

1. List each thing that changes the screen: taps, answers, timers, links, other screens.
2. Write `State`, `Action` and `Message`. Remove a stored value that another value gives.
3. Move the logic into `update`. Leave in the view only animation, focus and scroll.
4. Add the node. Drive the screen with `ls` and `do`, and read the state after each step.
5. Write one behavior test for each journey: real models, fixtures at the network,
   and a guard that fails the test on a real request.
6. When the screen sends, pays or deletes, continue with `walkable-core-explorer`.

Move one screen at a time. Keep each step releasable.
The node does not show pixels, so keep the visual checks that the project has.
