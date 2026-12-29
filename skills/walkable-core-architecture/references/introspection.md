# The introspection tree and the CLI

## The node

| Part | Content | Rule |
| --- | --- | --- |
| `name` | The name of the screen | Stable, because tests wait for it |
| `state` | The state as JSON | If a person can see it, it is here. No secret is here |
| `actions` | A name, the input fields, a closure | If a person can do it, it is here. The closure only calls `send` |
| `child` | The next node | The deepest node has the focus |

A node holds no condition. A condition in a node is logic that no test of `update` sees.
A container can lend actions to its children, for example `goBack` or `selectTab`.
Write the node in a separate file next to the model. For two or three screens, a macro costs more than it saves.

## The commands

```
ls                  the path, the name, the state and the actions of the focused screen
do ACTION [JSON]    runs one action and answers with the new screen
```

An unknown action is an error that lists the available actions. An agent repairs its call from that text.
`do` answers immediately. Work that takes time ends later, so a client polls `ls` for the state it expects.

## The transport

One request is one line of JSON, and one answer is one line of JSON.
A host process without a UI is enough for most work.
A debug build of the app can serve the same lines on a socket.

- Bind the socket to `127.0.0.1` or to a file, never to the network.
- Start it only on request: an argument or an environment variable.
- Keep the server and the nodes out of a release build,
  and check the release binary for their symbols. A linked module can stay in the binary without an import.

## Limits

- The focus hides paths.
  When a sheet is open, the tree shows only the sheet.
  A person can sometimes reach the screen below it, for example during an animation.
  Do not use "the CLI refuses it" as proof that a person cannot do it.
- The tree does not know whether a button is visible or enabled on the screen.
