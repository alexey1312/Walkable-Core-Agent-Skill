#!/usr/bin/env python3
"""Copy canonical references and scripts into each skill that uses them.

Each skill must work when installed alone, so shared files live in two places:
the canonical copy at the repository root and a copy inside every skill that
needs it. Edit the root copy, then run this script. `--check` fails when a copy
has drifted, which is what CI runs.
"""

from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

ARCHITECTURE, EXPLORER, TLA = "walkable-core-architecture", "walkable-core-explorer", "walkable-core-tla"
ALL_SKILLS = ["walkable-core", ARCHITECTURE, EXPLORER, TLA]

COPIES: dict[str, list[str]] = {
    "references/sources.md": ALL_SKILLS,
    "references/evidence.md": ["walkable-core", EXPLORER, TLA],
    "references/platforms/swift.md": [ARCHITECTURE, EXPLORER],
    "references/platforms/kotlin.md": [ARCHITECTURE, EXPLORER],
    "references/platforms/typescript.md": [ARCHITECTURE, EXPLORER],
    "scripts/mutation_check.py": ["walkable-core", EXPLORER, TLA],
    "scripts/run_tlc.py": [TLA],
}


def planned() -> list[tuple[Path, Path]]:
    return [(ROOT / relative, ROOT / "skills" / skill / relative) for relative, skills in COPIES.items() for skill in skills]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="Report drift without writing")
    args = parser.parse_args(argv)

    drifted = []
    for source, destination in planned():
        if destination.exists() and filecmp.cmp(source, destination, shallow=False):
            continue
        drifted.append(destination.relative_to(ROOT))
        if not args.check:
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)

    if args.check:
        for path in drifted:
            print(f"out of sync: {path}")
        if drifted:
            print("run: python3 scripts/sync_skill_copies.py")
            return 1
        print("all skill copies in sync")
        return 0
    print(f"updated {len(drifted)} file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
