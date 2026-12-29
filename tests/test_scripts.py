from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import run_tlc  # noqa: E402

VIOLATION = """\
Error: Invariant OneOrder is violated.
Error: The behavior up to this point is:
State 1: <Initial predicate>
/\\ phase = "idle"
/\\ orders = {}

State 2: <Next line 2, col 8 to line 2, col 42 of module M>
/\\ phase = "sending"
/\\ orders = { 1,
  2 }

48 states generated, 36 distinct states found, 16 states left on queue.
"""
CLEAN = """\
Model checking completed. No error has been found.
1,201 states generated, 1,082 distinct states found, 0 states left on queue.
"""


class TlcOutputTests(unittest.TestCase):
    def test_violation(self) -> None:
        source = ["Next ==", "    \\/ \\E k \\in network : ServerAccepts(k)"]
        result = run_tlc.parse(VIOLATION, {"M": source})
        self.assertEqual((result["status"], result["kind"], result["violated"]), ("violation", "invariant", "OneOrder"))
        self.assertEqual(result["actions"], ["ServerAccepts(k)"])
        self.assertEqual(result["trace"][1]["variables"]["orders"], "{ 1, 2 }")
        self.assertEqual(result["distinct_states"], 36)
        self.assertFalse(result["is_complete"])

    def test_clean_run(self) -> None:
        result = run_tlc.parse(CLEAN)
        self.assertEqual((result["status"], result["distinct_states"], result["is_complete"]), ("ok", 1082, True))

    def test_deadlock(self) -> None:
        result = run_tlc.parse("Error: Deadlock reached.\nError: The behavior up to this point is:\n")
        self.assertEqual((result["status"], result["kind"]), ("violation", "deadlock"))

    def test_an_unknown_output_is_not_a_pass(self) -> None:
        self.assertEqual(run_tlc.parse("Parsing or semantic analysis failed.")["status"], "error")

    def test_missing_jar_is_not_a_pass(self) -> None:
        model = ROOT / "skills/walkable-core-tla/examples/Outbox.tla"
        done = subprocess.run([sys.executable, str(ROOT / "scripts/run_tlc.py"), str(model), "--jar", "/no/such.jar"],
                              capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 2)
        self.assertIn("--download", done.stderr)


class MutationTests(unittest.TestCase):
    def run_check(self, mutants: list[dict], test: str) -> tuple[int, dict]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "code.py").write_text("limit = 1\nname = 'a'\n", encoding="utf-8")
            (root / "mutants.json").write_text(json.dumps({"mutants": mutants}), encoding="utf-8")
            done = subprocess.run(
                [sys.executable, str(ROOT / "scripts/mutation_check.py"), "--root", str(root),
                 str(root / "mutants.json"), "--", sys.executable, "-B", "-c", test],
                capture_output=True, text=True, check=False)
            self.assertEqual((root / "code.py").read_text(encoding="utf-8"), "limit = 1\nname = 'a'\n")
            return done.returncode, json.loads(done.stdout)

    TEST = "scope = {}; exec(open('code.py').read(), scope); assert scope['limit'] == 1, 'the ' + 'limit'"

    def mutant(self, **values: str) -> dict:
        return {"name": "m", "file": "code.py", "find": "limit = 1", "replace": "limit = 2", **values}

    def test_caught(self) -> None:
        code, report = self.run_check([self.mutant(expect="the limit")], self.TEST)
        self.assertEqual((code, report["results"][0]["status"]), (0, "caught"))

    def test_survived(self) -> None:
        code, report = self.run_check([self.mutant(find="'a'", replace="'b'")], self.TEST)
        self.assertEqual((code, report["results"][0]["status"]), (1, "survived"))

    def test_a_failure_for_a_different_reason_is_not_a_catch(self) -> None:
        code, report = self.run_check([self.mutant(replace="limit = = 2", expect="the limit")], self.TEST)
        self.assertEqual((code, report["results"][0]["status"]), (2, "invalid"))

    def test_the_text_must_occur_one_time(self) -> None:
        for find in ("no such text", "="):
            code, report = self.run_check([self.mutant(find=find)], self.TEST)
            self.assertEqual((code, report["results"][0]["status"]), (2, "invalid"))

    def test_a_file_outside_of_the_project_is_refused(self) -> None:
        code, report = self.run_check([self.mutant(file="../../etc/hosts")], self.TEST)
        self.assertEqual((code, report["results"][0]["status"]), (2, "invalid"))

    def test_the_command_must_pass_without_a_mutant(self) -> None:
        code, report = self.run_check([self.mutant()], "raise SystemExit(1)")
        self.assertEqual((code, report["is_valid"]), (2, False))


if __name__ == "__main__":
    unittest.main()
