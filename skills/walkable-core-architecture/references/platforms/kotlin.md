# Kotlin

Working example: `walkable-core-explorer`, `examples/kotlin`.

## Core

- Make the core a pure JVM module (`kotlin("jvm")`), or a common module in a multiplatform project. Without the Android plugin, an Android import does not compile.
- `fun update(state: State, event: Event): Pair<State, List<Effect>>` with a `data class` for the state and `sealed interface` for events.
- Use `when` without `else`, so the compiler reports a new event.
- Hold the state in a `MutableStateFlow`, and change it on one dispatcher. `StateFlow` drops equal and intermediate values:
  a view must not depend on each value.
- Keep one `Job` and a serial number for each effect identifier.
  Cancellation is cooperative: a blocking call continues, and its result can still arrive.
- `viewModelScope` ends with the screen. A write that must not be lost belongs in a longer scope or in WorkManager.
- A Kotlin extension cannot add an interface to a class, so write the introspection node as a separate class next to the model.

## Walk

- The walk compares nodes with `equals`. Use only `data class`, `enum`, `data object`, `List` and `Set`.
  An `Array` or a lambda in the state compares by identity, and the walk never ends.
- Use immutable lists. A `MutableList` in a visited node changes a key of the hash set.
- `examples/kotlin/run.sh` needs only `kotlinc` and `java`. In a Gradle project, put the walker in `src/test` and call it from a JUnit test.
