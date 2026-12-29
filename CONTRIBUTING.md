# Contributing

## Good contributions

- **A new platform**: a directory in `skills/walkable-core-explorer/examples/` with the same bug and the same trace,
  a `mutants.json`, a reference in `references/platforms/`, and a test in `tests/test_examples.py`.
- **A wrong statement** about a runtime, a language or TLC, with a small reproduction.
- **An eval case** for a behavior that the skills get wrong.

## Rules

- Edit shared files at the root, then run `python3 scripts/sync_skill_copies.py`.
- Use no Python package and no library in the examples.
- Use only invented data and invented applications.

## Checks

```bash
mise install
python3 scripts/sync_skill_copies.py --check
mise x -- python3 -m unittest discover -s tests -v
```

The TLC tests need `tla2tools.jar`. One run gets it:

```bash
mise x -- python3 scripts/run_tlc.py skills/walkable-core-tla/examples/Outbox.tla --download
```

This model has a bug on purpose, so the exit code is 1.

The mutants of one example:

```bash
cd skills/walkable-core-explorer/examples/typescript && python3 ../../../../scripts/mutation_check.py mutants.json -- node --test
```

## Evals

The cases have the format of `claude plugin eval`.
The staged copy keeps the graders away from the skills, because they are the answer key:

```bash
python3 scripts/stage_plugin_evals.py "$TMPDIR/walkable-eval"
```

```bash
claude plugin eval "$TMPDIR/walkable-eval" --trust-plugin --scaffold --allow-tools Bash Edit Write --no-publish --max-cost-usd 10
```

These runs cost money. Read some failed transcripts before you trust a number.

## Releasing

1. Change the version in the four manifests and merge it to `main`.
2. Push a tag `vX.Y.Z` with the same version, or start the `Release` workflow from `main`.

The workflow runs the checks, builds one `.skill` archive for each skill and publishes a GitHub release.
