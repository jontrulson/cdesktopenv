import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "ci-verify-recipe.py"
spec = importlib.util.spec_from_file_location("verify_recipe", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

ORIGINAL = b"pkgver=1\npkgrel=4\ndepends=(mksh)\nbuild() { make; }\n"
RECIPE = ORIGINAL + b"""
pkgver() {
    cd "$srcdir/code/cde"
    git describe --long --tags | sed 's/-/./g'
}
package() {
    install -Dm644 "$srcdir/code/cde/contrib/xinetd/cmsd" "$pkgdir/etc/xinetd.d/cmsd"
}
"""


class RecipeLayoutTests(unittest.TestCase):
    def test_real_git_version_with_and_without_a_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "code"
            (repo / "vague").mkdir(parents=True)

            def git(*args):
                return subprocess.check_output(
                    ["git", "-c", "user.name=CI", "-c", "user.email=ci@example.invalid",
                     "-c", "commit.gpgsign=false", *args], cwd=repo, text=True,
                ).strip()

            git("init", "--quiet")
            git("commit", "--quiet", "--allow-empty", "-m", "fixture")
            recipe = module.ci_recipe(RECIPE, "vague")
            self.assertIn(b'"$srcdir/code/vague/contrib/xinetd/cmsd"', recipe)

            def version():
                return subprocess.check_output(
                    ["bash", "-euc", 'srcdir=$1\n' + recipe.decode() + "pkgver", "_", tmp],
                    text=True,
                ).strip()

            self.assertEqual(version(), git("rev-parse", "--short", "HEAD"))
            git("tag", "--no-sign", "2.5.3")
            git("commit", "--quiet", "--allow-empty", "-m", "next")
            self.assertEqual(version(), git("describe", "--long", "--tags").replace("-", "."))

    def test_only_expected_patch_and_native_version_refresh_are_allowed(self):
        native = module.ci_recipe(RECIPE, "cde")
        self.assertEqual(native, RECIPE.replace(b"--tags", b"--tags --always"))
        fork = module.ci_recipe(RECIPE, "vague")
        module.verify(fork, fork.replace(b"pkgver=1", b"pkgver=ab01234"))
        for other in (native, RECIPE, fork.replace(b"--always", b"--all")):
            with self.assertRaises(ValueError):
                module.verify(fork, other)

    def test_reject_unsafe_paths_and_unknown_recipe_layouts(self):
        for name in ("../vague", "-option", "$(id)", "a/b", "x\ny"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                module.ci_recipe(RECIPE, name)
        for data in (ORIGINAL, RECIPE * 2, RECIPE.replace(b"/code/cde", b"/code/other")):
            with self.assertRaises(ValueError):
                module.ci_recipe(data, "vague")


class RecipeIntegrityTests(unittest.TestCase):
    def test_native_version_refresh_is_allowed(self):
        module.verify(ORIGINAL, ORIGINAL.replace(b"pkgver=1", b"pkgver=2.5.3.140.gabc")
                      .replace(b"pkgrel=4", b"pkgrel=1"))

    def test_compiler_override_is_rejected(self):
        with self.assertRaises(ValueError):
            module.verify(ORIGINAL, ORIGINAL.replace(b"make;", b"make CFLAGS=-w;"))

    def test_dependency_substitution_is_rejected(self):
        with self.assertRaises(ValueError):
            module.verify(ORIGINAL, ORIGINAL.replace(b"mksh", b"ksh"))

    def test_added_prepare_patch_is_rejected(self):
        with self.assertRaises(ValueError):
            module.verify(ORIGINAL, ORIGINAL + b"prepare() { patch -p1 < fix.patch; }\n")

    def test_auxiliary_line_change_is_rejected(self):
        with self.assertRaises(ValueError):
            module.verify(ORIGINAL, ORIGINAL + b"source=(replacement)\n")

    def test_trailing_shell_commands_are_rejected(self):
        for key in (b"pkgver=1", b"pkgrel=4"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                module.verify(ORIGINAL, ORIGINAL.replace(key, key + b"; export CFLAGS=-w"))

    def test_command_expansion_is_rejected(self):
        with self.assertRaises(ValueError):
            module.verify(ORIGINAL, ORIGINAL.replace(b"pkgver=1", b"pkgver=$(echo 1)"))

    def test_literal_quoted_versions_are_allowed(self):
        module.verify(ORIGINAL, ORIGINAL.replace(b"pkgver=1", b'pkgver="2.5.3"')
                      .replace(b"pkgrel=4", b"pkgrel='1.1'"))

    def test_duplicate_version_assignment_is_rejected(self):
        with self.assertRaises(ValueError):
            module.verify(ORIGINAL, ORIGINAL + b"pkgver=1\n")

    def test_changes_outside_version_assignments_are_rejected(self):
        with self.assertRaises(ValueError):
            module.verify(ORIGINAL, ORIGINAL.replace(b"pkgver=1\n", b"pkgver=1\nexport CFLAGS=-w\n"))
