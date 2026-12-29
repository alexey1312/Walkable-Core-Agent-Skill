# Swift

Working example: `walkable-core-explorer`, `examples/swift`.

## Core

- Make the core a SwiftPM target without SwiftUI, UIKit and AppKit. `swift test` then runs it on a Mac, and on Linux when Foundation is enough.
- Isolate the model to `@MainActor`. Keep `update` synchronous, so a caller sees the new state immediately after `send`.
- `update(_ state: inout State, _ event: Event) -> [Effect]` avoids a copy and is still a pure function for its callers.
- Make `State` a struct with `Equatable` and `Sendable`. Add `Codable` for the node and `Hashable` for the walk.
- A view holds an `@Observable` copy of the state and calls only `send(_:)`.
- Run each effect in a `Task`. Keep the task and a serial number under the identifier,
  and compare the serial number before you deliver the message. `Task.cancel()` is only a request: the closure can still end with a result.
- Inject the clock. Do not call `Date()` or `UUID()` in `update`.

## Walk

- Use `@testable import` when the operations of an effect are `internal`.
- A `State` without `Hashable` needs a key. Encode it with `JSONEncoder` and `.sortedKeys`, and hash the data in the world type.
  A dictionary with keys that are not `String` or `Int` encodes as an array without a fixed order. Sort it first.
- When `update` is a method, call it on one real model with a client that fails on each request:
  the walk passes its own `State`, so the object does not change. Check that `update` writes to no other property.
- Do not make the moves from a `Set` or a `Dictionary`. Their order changes between processes, and the trace changes too.

## Interface

- `.sheet(isPresented:)` can close by a swipe although the setter of the binding refuses the change.
  SwiftUI then shows the sheet again, and for a moment the screen below accepts a tap.
  Use `interactiveDismissDisabled(state.isSending)`, and keep the guard in `update` as well.
- In a test of the interface, do a control tap at the same point without the race. The position of a button can change with the state.
