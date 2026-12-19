"""Exercise desktop source selection from the repository root."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


RESOLVER = Path(__file__).resolve().parents[1] / "resolve-source-dir.sh"


class SourceLayoutTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.output = self.root / "env"

    def desktop(self, name):
        for marker in ("configure.ac", "autogen.sh", "programs/dtwm/Makefile.am",
                       "lib/DtSvc/Makefile.am"):
            path = self.root / name / marker
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()

    def resolve(self, expected=None, override=""):
        self.output.write_text("")
        result = subprocess.run(
            ["bash", str(RESOLVER)], cwd=self.root, text=True, capture_output=True,
            env={**os.environ, "GITHUB_ENV": str(self.output), "CDE_SOURCE_SUBDIR": override},
        )
        if expected is None:
            self.assertNotEqual(result.returncode, 0, result)
            self.assertEqual(self.output.read_text(), "")
        else:
            self.assertEqual(result.returncode, 0, result)
            self.assertEqual(self.output.read_text(), f"CDE_SOURCE_SUBDIR={expected}\n")

    def test_native_and_renamed_trees_with_unrelated_project(self):
        (self.root / "tools").mkdir()
        (self.root / "tools/configure.ac").touch()
        self.resolve()
        self.desktop("cde")
        self.resolve("cde")
        (self.root / "cde").rename(self.root / "vague")
        self.resolve("vague")
        (self.root / "vague").rename(self.root / "Other_Desktop-2.0+dev")
        self.resolve("Other_Desktop-2.0+dev")

    def test_ambiguous_checkout_requires_an_explicit_selection(self):
        self.desktop("cde")
        self.desktop("vague")
        self.resolve()
        self.resolve("vague", override="vague")
        self.resolve(override="missing")

    def test_rejects_symlinks_unsafe_names_and_nested_paths(self):
        self.desktop("nested/tree")
        (self.root / "link").symlink_to("nested/tree", target_is_directory=True)
        self.resolve()
        for name in ("nested/tree", "link", "../outside", ".", "-option", "x\nVAR=y"):
            with self.subTest(name=name):
                self.resolve(override=name)
        self.desktop("x\nVAR=y")
        self.resolve()
