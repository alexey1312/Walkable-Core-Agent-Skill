#!/usr/bin/env python3
"""Break the code on purpose and check that a test command notices it.

Each mutant is one exact text replacement. The script applies it to a temporary
copy of the project, runs the command there and expects a failure. It never
changes the project. Exit code: 0 when each mutant was caught, 1 when one
survived, 2 when the check itself is not valid.

The mutants file:

    {"mutants": [{"name": "...", "file": "src/a.ts", "find": "...", "replace": "...",
                  "expect": "a text that the output must contain"}]}

`expect` is optional but important: a mutant that does not compile also "fails",
and that proves nothing about the rules.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IGNORED = shutil.ignore_patterns(".git", "node_modules", ".build", "build", "DerivedData", "__pycache__", ".gradle")


def execute(command: list[str], directory: Path, timeout: int) -> tuple[int | None, str]:
    try:
        done = subprocess.run(command, cwd=directory, capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return None, "timeout"
    return done.returncode, done.stdout + done.stderr


def check(root: Path, mutants: list[dict], command: list[str], timeout: int) -> dict:
    report: dict = {"is_valid": True, "results": []}
    with tempfile.TemporaryDirectory(prefix="mutation-") as directory:
        copy = Path(directory).resolve() / root.name
        shutil.copytree(root, copy, ignore=IGNORED, symlinks=True)
        code, output = execute(command, copy, timeout)
        if code != 0:
            return {"is_valid": False, "error": "The command fails without a mutant.", "output": output[-3000:],
                    "results": []}
        for mutant in mutants:
            path = (copy / mutant["file"]).resolve()
            result = {"name": mutant["name"], "status": "caught"}
            report["results"].append(result)
            if copy not in path.parents or not path.is_file():
                result.update(status="invalid", reason="The file is not in the project.")
                continue
            source = path.read_text(encoding="utf-8")
            if source.count(mutant["find"]) != 1:
                result.update(status="invalid", reason=f"The text occurs {source.count(mutant['find'])} times, not 1.")
                continue
            path.write_text(source.replace(mutant["find"], mutant["replace"]), encoding="utf-8")
            code, output = execute(command, copy, timeout)
            path.write_text(source, encoding="utf-8")
            if code == 0:
                result["status"] = "survived"
            elif code is None:
                result.update(status="invalid", reason=f"No result in {timeout} s.")
            elif mutant.get("expect") and mutant["expect"] not in output:
                result.update(status="invalid", reason=f"It failed without the text {mutant['expect']!r}.",
                              output=output[-1500:])
    report["is_valid"] = all(result["status"] != "invalid" for result in report["results"])
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                     usage="%(prog)s [--root DIR] [--timeout S] mutants.json -- command ...")
    parser.add_argument("mutants", type=Path)
    parser.add_argument("--root", type=Path, default=Path(), help="The project to copy. Default: this directory")
    parser.add_argument("--timeout", type=int, default=300, help="Seconds for one run. Default: 300")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    mutants = json.loads(args.mutants.read_text(encoding="utf-8")).get("mutants", [])
    if not command or not mutants:
        print("Give at least one mutant, and the command after --.", file=sys.stderr)
        return 2
    report = check(args.root.resolve(), mutants, command, args.timeout)
    print(json.dumps(report, indent=2))
    if not report["is_valid"]:
        return 2
    return int(any(result["status"] == "survived" for result in report["results"]))


if __name__ == "__main__":
    sys.exit(main())
