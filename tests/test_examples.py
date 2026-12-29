"""Run the example in each language and in TLC, and compare the results.

A tool that is missing skips its test. In CI, WALK_REQUIRE_ALL=1 makes this a failure.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
EXAMPLES = ROOT / "skills/walkable-core-explorer/examples"
MODELS = ROOT / "skills/walkable-core-tla/examples"
sys.path.insert(0, str(ROOT / "scripts"))

import run_tlc  # noqa: E402

TRACE = ["open A", "confirm", "server accepts", "open B"]
RULE = "no order is lost"
STATES = {"buggy": 15, "fixed": 12}
# The names of the actions in the model.
ACTIONS = {'Open("A")': "open A", 'Open("B")': "open B", "Confirm": "confirm", "ServerAccepts(r)": "server accepts"}


class ExampleTests(unittest.TestCase):
    def need(self, condition: object, what: str) -> None:
        if not condition:
            if os.environ.get("WALK_REQUIRE_ALL"):
                self.fail(f"{what} is missing")
            self.skipTest(f"{what} is missing")

    def compare(self, command: list[str], directory: Path) -> None:
        for version, states in STATES.items():
            with self.subTest(version):
                done = subprocess.run([*command, version], cwd=directory, capture_output=True, text=True, check=False)
                self.assertEqual(done.returncode, 0, done.stderr)
                result = json.loads(done.stdout.strip().splitlines()[-1])
                is_buggy = version == "buggy"
                self.assertEqual(result["trace"], TRACE if is_buggy else [])
                self.assertEqual(result["rule"], RULE if is_buggy else None)
                self.assertEqual(result["states"], states)
                self.assertEqual(result["complete"], not is_buggy)

    def test_typescript(self) -> None:
        node = shutil.which("node")
        version = subprocess.run([node, "--version"], capture_output=True, text=True, check=False).stdout if node else ""
        major = re.match(r"v(\d+)", version)
        self.need(major and int(major[1]) >= 24, "Node 24")
        self.compare(["node", "world.ts"], EXAMPLES / "typescript")

    def test_swift(self) -> None:
        self.need(shutil.which("swift"), "Swift")
        self.compare(["swift", "run", "-q", "walk"], EXAMPLES / "swift")

    def test_kotlin(self) -> None:
        self.need(shutil.which("kotlinc") and run_tlc.find_java(), "Kotlin")
        self.compare(["./run.sh"], EXAMPLES / "kotlin")

    def tlc(self, model: str, config: str) -> dict:
        java, jar = run_tlc.find_java(), run_tlc.default_jar()
        self.need(java and jar.is_file(), "TLC")
        return run_tlc.run(MODELS / f"{model}.tla", MODELS / f"{config}.cfg", jar.resolve(), java, "1", 120, [])

    def test_tlc_gives_the_same_trace(self) -> None:
        result = self.tlc("Checkout", "Checkout")
        self.assertEqual(result["violated"], "NoLostOrder")
        self.assertEqual([ACTIONS.get(action) for action in result["actions"]], TRACE)
        self.assertEqual(result["distinct_states"], STATES["buggy"])

    def test_tlc_accepts_the_fix(self) -> None:
        for model, config, states in (("Checkout", "CheckoutFixed", STATES["fixed"]), ("Outbox", "OutboxFixed", 82)):
            with self.subTest(config):
                result = self.tlc(model, config)
                self.assertEqual((result["status"], result["is_complete"]), ("ok", True), result.get("output"))
                self.assertEqual(result["distinct_states"], states)

    def test_tlc_finds_the_second_order(self) -> None:
        result = self.tlc("Outbox", "Outbox")
        self.assertEqual(result["violated"], "OneOrder")
        self.assertEqual(result["actions"], ["Confirm", "ServerAccepts(k)", "Restart", "Confirm", "ServerAccepts(k)"])

    def test_tlc_reaches_each_goal(self) -> None:
        for model, config in (("Checkout", "CheckoutGoalSent"), ("Checkout", "CheckoutGoalWarned"),
                              ("Outbox", "OutboxGoalDone")):
            with self.subTest(config):
                self.assertEqual(self.tlc(model, config)["status"], "violation")


if __name__ == "__main__":
    unittest.main()
