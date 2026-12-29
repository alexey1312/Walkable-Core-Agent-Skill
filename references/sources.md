# Sources

Say which statement comes from a source and which one is an inference.
Read on 2026-12-29.

## Reflex: an architecture for building mobile apps with agents

<https://shopify.engineering/reflex> — Thiago Magalhaes, Shopify Engineering, 5 November 2026.

- Four parts: a core without UI imports, a strict contract for each view model in the style of Elm,
  introspection of the view models as JSON, and a CLI.
- `State`, `Action` and an internal `Message`. `update` is the only place that changes the state.
- Services are protocols in the constructor. Navigation is state of the core.
- A node has `name`, `state`, `actions` and `child`. The CLI focuses the deepest node and has `ls` and `do`.
- Behavior tests use real reducers, services and navigation, with fixtures at the network. A real request fails the test.
- Swift and Kotlin apps are separate. One test file drives both.
- Shopify reports more than 1,700 behavior tests in about four minutes on CI.
- There is no library. The article is the only publication.

**The article does not describe** effects as values, cancellation, late answers, state exploration or model checking.
Everything about these subjects in these skills is our own work or comes from the sources below.

## Trying Formal Methods in an iOS App With TLA+

<https://samwize.com/2026/12/25/formal-methods-for-ios-with-tla-plus/> — 25 December 2026.

- An export goes to the wrong workspace, because the code reads a shared selection two times with a wait between them.
- A small model, one invariant, a counterexample of four steps, then a Swift test that repeats it.
- After the fix is removed from the Swift code, the test fails and TLC still passes.
- For a case that you can already describe, a unit test is enough. A model helps when you cannot list the sequences.
- An agent can find the writes, write the model, run TLC and write the test. A person reviews the assumptions.

## ADR 0007 of Reachy Mini for Swift

<https://github.com/alexey1312/reachy-mini-swift/blob/main/docs/adr/0007-introspection-tree.md>

A partial adoption with measured costs: the introspection tree without reducers, and the reasons.

## TLA+ tools

<https://github.com/tlaplus/tlaplus/releases> — `tla2tools.jar`, release v1.8.0.
The project has published new builds under the same tag, so `run_tlc.py` checks a digest.
Language reference: <https://lamport.azurewebsites.net/tla/tla.html>.

## Not related

[Reflex](https://reflex.dev) is a Python web framework with the same name. These skills do not cover it.
