#!/usr/bin/env python3
"""Tests of the lint target and of the CI steps that run the docs and lint checks (KCI-MIND-05).

Each lint rule has an input it must reject, so a change to the linter cannot silently weaken it. The CI
tests read the workflow files and the Makefile as text: they show the checks are wired in, not that CI ran.
Standard library only.
"""
import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LINT = ROOT / "scripts" / "lint.py"
DOCS_CHECK = ROOT / "scripts" / "docs_check.py"


def load_lint():
    spec = importlib.util.spec_from_file_location("kritva_mind_lint", LINT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# One input per rule that the linter must reject, with the file's path relative to the scan root.
MUST_FAIL = {
    "L001": ("scripts/x.py", "def f(:\n    pass\n"),
    "L002": ("scripts/x.py", "import os\n"),
    "L003": ("scripts/x.py", "from os import *\n"),
    "L004": ("scripts/x.py", "try:\n    pass\nexcept:\n    pass\n"),
    "L005": ("scripts/x.py", "def f(a=[]):\n    return a\n"),
    "L006": ("scripts/x.py", "x = 1 \n"),
    "L007": ("scripts/x.py", "x = 1"),
    "L008": ("src/kritva_mind/x.py", "print('hello')\n"),
    "L009": ("src/kritva_mind/x.py", "import jsonschema\n\njsonschema.validate\n"),
}


class Rules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lint = load_lint()

    def _codes(self, rel, text):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            return [code for _, code, _ in self.lint.check_file(path, root=root)]

    def test_every_rule_rejects_its_must_fail_input(self):
        for code, (rel, text) in MUST_FAIL.items():
            with self.subTest(rule=code):
                self.assertIn(code, self._codes(rel, text))

    def test_clean_input_passes(self):
        text = '"""Doc."""\nimport os\n\n\ndef f(a=None):\n    return os.sep, a\n'
        self.assertEqual(self._codes("src/kritva_mind/x.py", text), [])

    def test_the_command_line_module_may_print(self):
        # The validator's command line prints its report; the rest of the library must not.
        self.assertEqual(self._codes("src/kritva_mind/__main__.py", "print('report')\n"), [])

    def test_the_test_helper_import_is_a_side_effect_import(self):
        # Tests import _helpers to put src/ on sys.path; that import is used even if no name from it is.
        self.assertEqual(self._codes("tests/validator/test_x.py", "import _helpers\n"), [])
        self.assertIn("L002", self._codes("tests/validator/test_x.py", "import json\n"))

    def test_noqa_opts_a_line_out_of_l002_only(self):
        self.assertEqual(self._codes("scripts/x.py", "import os  # noqa\n"), [])
        self.assertIn("L004", self._codes("scripts/x.py", "try:\n    pass\nexcept:  # noqa\n    pass\n"))


class Repository(unittest.TestCase):
    def _run(self, *args):
        return subprocess.run([sys.executable, "-I", str(LINT), *args], cwd=ROOT, capture_output=True, text=True)

    def test_the_repository_is_clean(self):
        r = self._run()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"lint: \d+ files, 0 finding\(s\)")

    def test_a_missing_path_is_a_usage_error(self):
        r = self._run("no-such-path")
        self.assertEqual(r.returncode, 2)
        self.assertIn("lint: no such path no-such-path", r.stderr)


class DocsCheck(unittest.TestCase):
    def test_a_broken_relative_link_fails_docs_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            shutil.copy(DOCS_CHECK, root / "scripts" / "docs_check.py")
            (root / "README.md").write_text("[ok](README.md) [gone](missing.md)\n", encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", str(root / "scripts" / "docs_check.py")], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("broken link missing.md", r.stdout)


class Wiring(unittest.TestCase):
    def _text(self, rel):
        return (ROOT / rel).read_text(encoding="utf-8")

    def _target(self, name):
        m = re.search(rf"^{re.escape(name)}:.*\n((?:\t.*\n)+)", self._text("Makefile"), re.MULTILINE)
        self.assertIsNotNone(m, f"no {name} target")
        return m.group(1)

    def test_make_lint_runs_the_linter_and_its_tests(self):
        recipe = self._target("lint")
        self.assertNotIn("not_implemented", recipe)
        self.assertIn("scripts/lint.py", recipe)
        self.assertIn("tests/lint_check", recipe)

    def test_preflight_runs_lint_and_docs_check(self):
        steps = re.search(r"^PREFLIGHT_STEPS := (.*)$", self._text("Makefile"), re.MULTILINE).group(1).split()
        self.assertIn("lint", steps)
        self.assertIn("docs-check", steps)

    def test_ci_runs_docs_check_and_lint(self):
        runs = {}
        for wf in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
            runs[wf.name] = re.findall(r"^\s*run: (.*)$", wf.read_text(encoding="utf-8"), re.MULTILINE)
        flat = [cmd for cmds in runs.values() for cmd in cmds]
        self.assertTrue(any(re.search(r"\bmake (\S+ )*docs-check\b|scripts/docs_check\.py", c) for c in flat), runs)
        self.assertTrue(any(re.search(r"\bmake (\S+ )*lint\b|scripts/lint\.py", c) for c in flat), runs)


if __name__ == "__main__":
    unittest.main()
