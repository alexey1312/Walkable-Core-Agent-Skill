# Agent guidance

This repository contains Agent Skills about app architecture, state exploration and TLA+.

- **Everything is in English**: files, branches, commits, pull requests.
  Write short sentences with the active voice. Write Markdown with semantic line breaks.
- **The examples are one example.**
  Swift, Kotlin, TypeScript and `Checkout.tla` have the same bug, the same trace and the same numbers of states.
  Change all of them together. `tests/test_examples.py` compares them.
- **The explorer calls the real `update`.** Do not put a copy of the reducer into a harness.
- **Honest results.** Do not write "verified" or "proved" about an application.
  `references/evidence.md` has the permitted claims. A tool that did not run is never a pass.
- **Say what comes from a source.** Shopify's article does not describe effects, cancellation or exploration.
  `references/sources.md` separates the sources from our own work.
- **No private material.** Do not add code, names or findings from a private project or from an unpublished bug.
- **Shared files have one source.** Edit `references/` and `scripts/` at the root,
  then run `python3 scripts/sync_skill_copies.py`.
- **A skill must work alone.** It names only files inside of its own directory.
- **The scripts do not change a project.** They work on temporary copies. Keep the tests that check this.
- **A new rule in an example needs a mutant** in its `mutants.json`.
- **A change of behavior needs an eval case** in `skills/<skill>/evals/<case>/`.
- Keep the version the same in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`,
  `.cursor-plugin/plugin.json` and `agents/openai.yaml`.

Run before you complete a change:

```bash
python3 scripts/sync_skill_copies.py --check
python3 -m unittest discover -s tests -v
```

`mise install` gets Java, Kotlin and Node for the examples. Without a tool, its test is skipped.
A skipped test is not a pass: say which ones did not run.
