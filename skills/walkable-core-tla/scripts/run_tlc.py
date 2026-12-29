#!/usr/bin/env python3
"""Run TLC on a TLA+ model and print the result as JSON.

TLC runs in a temporary copy of the model directory, so it leaves no files in the
project. The trace uses the action names of the model. Exit code: 0 for no
violation, 1 for a violation, 2 when TLC gave no result.

A goal is a rule that must fail. Pass it with `--expect-violation`: then a
violation gives exit code 0, and a clean run gives exit code 1.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

VERSION = "v1.8.0"
URL = f"https://github.com/tlaplus/tlaplus/releases/download/{VERSION}/tla2tools.jar"
# The digest that GitHub showed on 2026-12-29. The project published new files under this tag before.
SHA256 = "660e7b331afbf57249801377f8352d12d953c838bf94e1dedd6b4c42bc6766c8"

STATE = re.compile(r"^State (\d+): <(.+)>$")
LOCATION = re.compile(r"^(?P<name>.*?) line (?P<line>\d+), col (?P<col>\d+) to line (?P<end>\d+), col (?P<endcol>\d+) of module (?P<module>\w+)$")
COUNTS = re.compile(r"^([\d,]+) states generated, ([\d,]+) distinct states found, ([\d,]+) states left on queue")
CALL = re.compile(r"([A-Za-z_]\w*(?:\([^()]*\))?)\s*$")
PROBLEMS = (
    (re.compile(r"^Error: Invariant (\S+) is violated"), "invariant"),
    (re.compile(r"^Error: Action property (.+) is violated"), "property"),
    (re.compile(r"^Error: Temporal propert(?:y|ies) (?:(\S+) )?(?:was|were) violated"), "property"),
    (re.compile(r"^Error: Deadlock reached"), "deadlock"),
)


def default_jar() -> Path:
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    return Path(os.environ.get("TLA2TOOLS_JAR") or cache / "tla2tools" / VERSION / "tla2tools.jar")


def download(jar: Path, sha256: str) -> None:
    with urllib.request.urlopen(URL, timeout=60) as response:
        data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != sha256:
        raise SystemExit(
            f"The digest of {URL} is {digest}, not {sha256}. The file can be a new build of the same tag. "
            "Check the release page, then pass --sha256 with the new digest."
        )
    jar.parent.mkdir(parents=True, exist_ok=True)
    jar.write_bytes(data)


def find_java() -> str | None:
    """macOS has a `java` that only prints a message, so the version must run."""
    home = os.environ.get("JAVA_HOME")
    candidates = [[str(Path(home) / "bin" / "java")]] if home else []
    candidates.append(["java"])
    for command in candidates:
        try:
            if subprocess.run([*command, "-version"], capture_output=True, check=False).returncode == 0:
                return command[0]
        except OSError:
            continue
    if shutil.which("mise"):
        found = subprocess.run(["mise", "which", "java"], capture_output=True, text=True, check=False)
        if found.returncode == 0 and found.stdout.strip():
            return found.stdout.strip()
    return None


def action_name(text: str, sources: dict[str, list[str]]) -> str:
    """TLC gives a name to most actions. For `\\E r \\in S : Accept(r)` with a changing S, it gives
    only the place in `Next`, so read the name from the source."""
    match = LOCATION.match(text)
    if not match:
        return text
    lines = sources.get(match["module"], [])
    name, number = match["name"], int(match["line"])
    if name == "Next" and match["line"] == match["end"] and number <= len(lines):
        call = CALL.search(lines[number - 1][int(match["col"]) - 1 : int(match["endcol"])])
        if call:
            return call[1]
    return name


def parse(output: str, sources: dict[str, list[str]] | None = None) -> dict:
    result: dict = {"status": "error", "violated": None, "kind": None, "distinct_states": None,
                    "is_complete": False, "trace": []}
    state: dict | None = None
    variable = None
    for line in output.splitlines():
        for pattern, kind in PROBLEMS:
            match = pattern.match(line)
            if match and result["status"] == "error":
                name = match[1] if pattern.groups else None
                result.update(status="violation", kind=kind, violated=name)
        if line.startswith("Model checking completed. No error has been found."):
            result["status"] = "ok"
        counts = COUNTS.match(line)
        if counts:
            result["distinct_states"] = int(counts[2].replace(",", ""))
            result["is_complete"] = counts[3] == "0"
        start = STATE.match(line)
        if start:
            action = None if start[2] == "Initial predicate" else action_name(start[2], sources or {})
            state = {"action": action, "variables": {}}
            result["trace"].append(state)
            variable = None
        elif state is not None and not line.strip():
            state = None
        elif state is not None:
            entry = re.match(r"^(?:/\\ )?(\w+) = (.*)$", line)
            if entry:
                variable = entry[1]
                state["variables"][variable] = entry[2]
            elif variable:
                state["variables"][variable] += " " + line.strip()
    result["actions"] = [step["action"] for step in result["trace"] if step["action"]]
    return result


def run(model: Path, config: Path, jar: Path, java: str, workers: str, timeout: int, extra: list[str]) -> dict:
    with tempfile.TemporaryDirectory(prefix="tlc-") as directory:
        work = Path(directory)
        for source in model.parent.glob("*.tla"):
            shutil.copy2(source, work)
        shutil.copy2(config, work / "check.cfg")
        command = [java, "-XX:+UseParallelGC", f"-Djava.io.tmpdir={work}", "-cp", str(jar), "tlc2.TLC",
                   "-workers", workers, "-noGenerateSpecTE", "-metadir", str(work / "states"),
                   "-config", "check.cfg", *extra, model.name]
        try:
            done = subprocess.run(command, cwd=work, capture_output=True, text=True, timeout=timeout, check=False)
        except subprocess.TimeoutExpired:
            return {"status": "timeout", "violated": None, "kind": None, "distinct_states": None,
                    "is_complete": False, "trace": [], "actions": [],
                    "output": f"TLC did not finish in {timeout} s. Make the constants smaller."}
        sources = {path.stem: path.read_text(encoding="utf-8").splitlines() for path in work.glob("*.tla")}
    result = parse(done.stdout, sources)
    if result["status"] == "error":
        result["output"] = (done.stdout + done.stderr)[-4000:]
    return result


def text(result: dict) -> str:
    lines = [f"{result['status']}: {result['violated'] or result['kind'] or ''}".rstrip(": ")]
    lines.append(f"distinct states: {result['distinct_states']}, all states visited: {result['is_complete']}")
    previous: dict = {}
    for number, step in enumerate(result["trace"]):
        changed = {key: value for key, value in step["variables"].items() if previous.get(key) != value}
        values = ", ".join(f"{key} = {value}" for key, value in changed.items())
        lines.append(f"{number}. {step['action'] or 'start'}  [{values}]")
        previous = step["variables"]
    if "output" in result:
        lines.append(result["output"])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("model", type=Path, help="The .tla file")
    parser.add_argument("--config", type=Path, help="The .cfg file. Default: the name of the model")
    parser.add_argument("--jar", type=Path, default=default_jar(), help="tla2tools.jar. Also: TLA2TOOLS_JAR")
    parser.add_argument("--download", action="store_true", help=f"Get {URL} when the jar is missing")
    parser.add_argument("--sha256", default=SHA256, help="The digest that a download must have")
    # With one worker, TLC gives the same shortest trace each time.
    parser.add_argument("--workers", default="1", help="Threads, or auto. Default: 1, for a stable shortest trace")
    parser.add_argument("--timeout", type=int, default=300, help="Seconds. Default: 300")
    parser.add_argument("--expect-violation", action="store_true", help="The rule is a goal, so it must fail")
    parser.add_argument("--format", choices=["json", "text"], default="json")
    parser.add_argument("extra", nargs="*", help="More TLC options after --, for example -deadlock")
    args = parser.parse_args(argv)
    config = args.config or args.model.with_suffix(".cfg")
    for path in (args.model, config):
        if not path.is_file():
            print(f"No such file: {path}", file=sys.stderr)
            return 2
    if not args.jar.is_file():
        if not args.download:
            print(f"No tla2tools.jar at {args.jar}. Ask the person, then pass --download, or set TLA2TOOLS_JAR.",
                  file=sys.stderr)
            return 2
        download(args.jar, args.sha256)
    java = find_java()
    if java is None:
        print("No Java runtime. TLC needs Java 11 or later.", file=sys.stderr)
        return 2
    result = run(args.model.resolve(), config.resolve(), args.jar.resolve(), java, args.workers, args.timeout, args.extra)
    print(json.dumps(result, indent=2) if args.format == "json" else text(result))
    if result["status"] not in ("ok", "violation"):
        return 2
    return int((result["status"] == "violation") != args.expect_violation)


if __name__ == "__main__":
    sys.exit(main())
