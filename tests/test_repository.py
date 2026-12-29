from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
SKILLS = sorted(path.name for path in (ROOT / "skills").iterdir() if path.is_dir())


def load(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def frontmatter(skill: str) -> tuple[str, str]:
    text = (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"^---\nname: (\S+)\ndescription: >-\n(.*?)\n---\n", text, re.S)
    assert match, f"{skill}: the frontmatter must have a name and a description"
    return match[1], re.sub(r"\s+", " ", match[2]).strip()


class ManifestTests(unittest.TestCase):
    def test_each_manifest_lists_every_skill(self) -> None:
        lists = {
            ".claude-plugin/plugin.json": load(".claude-plugin/plugin.json")["skills"],
            ".cursor-plugin/plugin.json": load(".cursor-plugin/plugin.json")["skills"],
            "package.json": load("package.json")["pi"]["skills"],
        }
        for manifest, paths in lists.items():
            with self.subTest(manifest):
                self.assertEqual(sorted(Path(path).name for path in paths), SKILLS)
        openai = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8")
        for skill in SKILLS:
            self.assertIn(f"  - {skill}\n", openai)

    def test_versions_agree(self) -> None:
        plugin = load(".claude-plugin/plugin.json")
        marketplace = load(".claude-plugin/marketplace.json")
        entry = next(item for item in marketplace["plugins"] if item["name"] == plugin["name"])
        versions = {marketplace["version"], entry["version"], load(".cursor-plugin/plugin.json")["version"]}
        self.assertEqual(versions, {plugin["version"]})
        self.assertIn(f'version: "{plugin["version"]}"', (ROOT / "agents/openai.yaml").read_text(encoding="utf-8"))


class SkillTests(unittest.TestCase):
    def test_frontmatter(self) -> None:
        for skill in SKILLS:
            with self.subTest(skill):
                name, description = frontmatter(skill)
                self.assertEqual(name, skill)
                self.assertLessEqual(len(description), 1024)

    def test_files_that_a_skill_names_exist(self) -> None:
        """A skill can be installed alone, so each path must be inside of it."""
        pattern = re.compile(r"`((?:references|scripts|examples)/[\w./-]+)`")
        for skill in SKILLS:
            root = ROOT / "skills" / skill
            for document in [root / "SKILL.md", *(root / "references").glob("*.md")]:
                for relative in pattern.findall(document.read_text(encoding="utf-8")):
                    with self.subTest(f"{skill}: {relative}"):
                        self.assertTrue((root / relative).exists())

    def test_local_links_work(self) -> None:
        for document in ROOT.rglob("*.md"):
            if {".build", "node_modules"} & set(document.parts):
                continue
            for link in re.findall(r"\]\((?!https?://|#|mailto:)([^)#]+)", document.read_text(encoding="utf-8")):
                with self.subTest(f"{document.relative_to(ROOT)}: {link}"):
                    self.assertTrue((document.parent / link).exists())

    def test_copies_are_in_sync(self) -> None:
        done = subprocess.run([sys.executable, str(ROOT / "scripts/sync_skill_copies.py"), "--check"],
                              capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 0, done.stdout)


class EvalTests(unittest.TestCase):
    def test_cases_are_complete(self) -> None:
        cases = list(ROOT.glob("skills/*/evals/*/prompt.md"))
        self.assertTrue(cases)
        for prompt in cases:
            case = prompt.parent
            with self.subTest(case.name):
                definition = (case / "case.yaml").read_text(encoding="utf-8")
                self.assertIn(f"name: {case.name}\n", definition)
                self.assertTrue(list((case / "graders").glob("*.md")))
                self.assertEqual((case / "files").exists(), "scaffold_script" in definition)

    def test_trigger_queries_have_both_kinds(self) -> None:
        for skill in SKILLS:
            queries = load(f"skills/{skill}/evals/trigger-evals.json")
            self.assertEqual({query["should_trigger"] for query in queries}, {True, False}, skill)

    def test_stage_has_no_answer_key_in_the_skills(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "stage"
            done = subprocess.run([sys.executable, str(ROOT / "scripts/stage_plugin_evals.py"), str(output)],
                                  capture_output=True, text=True, check=False)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertFalse(list((output / "skills").rglob("graders")))
            self.assertEqual(len(list((output / "evals").iterdir())), len(done.stdout.split()))

    def test_packages_have_no_evals(self) -> None:
        import zipfile

        with tempfile.TemporaryDirectory() as directory:
            subprocess.run([sys.executable, str(ROOT / "scripts/package_skills.py"), "--output", directory],
                           capture_output=True, check=True)
            archives = sorted(Path(directory).glob("*.skill"))
            self.assertEqual(sorted(path.stem for path in archives), SKILLS)
            for path in archives:
                names = zipfile.ZipFile(path).namelist()
                self.assertIn(f"{path.stem}/SKILL.md", names)
                self.assertFalse([name for name in names if "/evals/" in name or "/.build/" in name])


if __name__ == "__main__":
    unittest.main()
