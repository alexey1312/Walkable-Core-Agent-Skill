#!/usr/bin/env python3
"""Stage the plugin and its eval cases for `claude plugin eval`.

The graders are the answer key, and an agent can read the directory of its skill.
So the staged skills have no `evals/`, and the cases go to `<out>/evals/<skill>--<case>/`.
Give a directory outside of the repository.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def stage(output: Path) -> list[str]:
    if output.exists():
        raise SystemExit(f"{output} exists. Give a new directory.")
    if ROOT in output.resolve().parents:
        raise SystemExit("Give a directory outside of the repository.")
    ignore = shutil.ignore_patterns("evals", ".build", "node_modules", "__pycache__", ".DS_Store")
    shutil.copytree(ROOT / "skills", output / "skills", ignore=ignore)
    shutil.copytree(ROOT / ".claude-plugin", output / ".claude-plugin")
    names = []
    for prompt in sorted(ROOT.glob("skills/*/evals/*/prompt.md")):
        case = prompt.parent
        name = f"{case.parents[1].name}--{case.name}"
        target = output / "evals" / name
        shutil.copytree(case, target)
        definition = target / "case.yaml"
        text = definition.read_text(encoding="utf-8").replace(f"name: {case.name}\n", f"name: {name}\n", 1)
        definition.write_text(text, encoding="utf-8")
        names.append(name)
    return names


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path)
    print("\n".join(stage(parser.parse_args(argv).output)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
