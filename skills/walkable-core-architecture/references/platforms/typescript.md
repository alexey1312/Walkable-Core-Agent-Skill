# TypeScript

Working example: `walkable-core-explorer`, `examples/typescript`.

## Core

- Put the core in a package without `react`, `vue` or DOM types: set `"lib": ["ES2024"]` without `"DOM"`, so the compiler reports a browser API.
- `(state: State, event: Event) => [State, Effect[]]` with a discriminated union for the events. Check the end of the `switch` with `never`.
- A usual React or Redux reducer returns only the state. For the walk, the effects must be visible.
  Return them as values, or let the harness note them from the event and say that this list is written by hand.
- React calls a reducer two times in Strict Mode. A request inside a reducer goes out two times, so return an effect.
- Keep one `AbortController` and a serial number for each effect identifier.
  `abort()` rejects the `fetch` in the browser. The server can continue.
- Do not read `Date.now()`, `Math.random()` or `localStorage` in `update`.

## Walk

- The default key is `JSON.stringify`. It needs plain data.
  A `Map` and a `Set` become `{}`, and `undefined` disappears, so different states get one key and the walk **skips them without a message**. Give your own `key` for such a state.
- `JSON.stringify` keeps the order of insertion. `{a, b}` and `{b, a}` get two keys. This costs time, but it hides nothing.
- A state must be immutable. Freeze the start state in the harness, and a write to it fails in strict mode.
- Node 24 runs `.ts` files without a build when the types can be erased: no `enum`, no parameter properties.
  `node --test` is enough. In a project, use the test runner of the project.
