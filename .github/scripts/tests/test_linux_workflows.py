"""Exercise the Bash steps used by the Linux package workflows."""
from pathlib import Path
import os
import re
import subprocess
import tempfile
import textwrap
import unittest


WORKFLOWS = Path(__file__).resolve().parents[2] / "workflows"
PACKAGE_WORKFLOWS = sorted(WORKFLOWS.glob("package-debian-*.yml")) + sorted(
    WORKFLOWS.glob("package-ubuntu-*.yml")
)


def shell_step(workflow, step_id):
    text = workflow.read_text()
    marker = f"        id: {step_id}\n"
    after_id = text.split(marker, 1)[1]
    script = after_id.split("        run: |\n", 1)[1]
    return textwrap.dedent(re.split(r"(?m)^      - name: ", script, maxsplit=1)[0])


class PackageWorkflowTests(unittest.TestCase):
    def setUp(self):
        tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(tempdir.cleanup)
        self.root = Path(tempdir.name)
        self.bin_dir = self.root / "bin"
        self.bin_dir.mkdir()
        self.env = {
            **os.environ,
            "GITHUB_WORKSPACE": str(self.root),
            "GITHUB_OUTPUT": str(self.root / "output"),
            "CDE_SOURCE_SUBDIR": "vague",
            "RUNNER_TEMP": str(self.root),
            "PATH": f"{self.bin_dir}:{os.environ['PATH']}",
        }
        self.stub("sudo", 'exec "$@"')
        self.stub("apt-get", "exit 0")

    def stub(self, command, script):
        exe = self.bin_dir / command
        exe.write_text(f"#!/bin/sh\n{script}\n")
        exe.chmod(0o755)

    def run_step(self, workflow, step_id):
        return subprocess.run(
            ["bash", "-c", shell_step(workflow, step_id)],
            env=self.env,
            cwd=self.root,
            text=True,
            capture_output=True,
            timeout=15,
        )

    def test_build_rejects_failed_logger_and_preserves_build_status(self):
        log = self.root / "package-build.log"
        log.symlink_to("/dev/full")
        self.stub("dpkg-buildpackage", 'echo "Build output"; exit "$BUILD_STATUS"')
        for workflow in PACKAGE_WORKFLOWS:
            for status, expected in [(0, 1), (7, 7)]:
                with self.subTest(workflow=workflow.name, build_status=status):
                    self.env["BUILD_STATUS"] = str(status)
                    result = self.run_step(workflow, "package_build")
                    self.assertEqual(result.returncode, expected, result)
                    self.assertIn("log capture failed", result.stderr)

    def test_copy_failure_is_fatal_even_with_a_deb_in_the_output(self):
        (self.root / "cde-desktop_1_amd64.deb").touch()
        (self.root / "cde-desktop_1_amd64.changes").touch()
        self.stub("dpkg-deb", "exit 0")
        self.stub("cp", '''
for name do
    case "$name" in
        *.changes) changes="$name" ;;
        *.deb) cp_deb="$name" ;;
    esac
done
if [ -n "${cp_deb-}" ]; then
    command /usr/bin/cp "$cp_deb" out/ || exit
fi
if [ -n "${changes-}" ]; then
    printf 'simulated artifact copy failure\\n' >&2
    exit 9
fi
''')
        for workflow in PACKAGE_WORKFLOWS:
            with self.subTest(workflow=workflow.name):
                result = self.run_step(workflow, "package_collect")
                self.assertNotEqual(result.returncode, 0, result)
                self.assertIn("artifact copy failure", result.stderr)
                self.assertTrue((self.root / "out/cde-desktop_1_amd64.deb").is_file())

    def test_install_all_declared_packages_without_debug_symbols(self):
        (self.root / "vague").mkdir()
        (self.root / "artifact").symlink_to("out", target_is_directory=True)
        self.stub("dpkg-parsechangelog", '''
test "$PWD" = "$GITHUB_WORKSPACE/vague" || exit 1
test "$*" = "--show-field Source" || exit 1
echo renamed-source
''')
        self.stub("dh_listpackages", "printf '%s\\n' desktop desktop-data desktop-doc")
        self.stub("dpkg-deb", '''
if [ "$1" = -f ]; then
    filename=${2##*/}
    echo "${filename%%_*}"
fi
''')
        self.stub("apt-get", "printf '%s\\n' \"$@\" >> apt-args")
        debs = ["desktop_1_amd64.deb", "desktop-data_1_all.deb", "desktop-doc_1_all.deb"]
        for name in debs + ["desktop-dbgsym_1_amd64.deb"]:
            (self.root / name).touch()
        for workflow in PACKAGE_WORKFLOWS:
            with self.subTest(workflow=workflow.name):
                args = self.root / "apt-args"
                args.write_text("")
                output = self.root / "output"
                output.write_text("")
                for step in ("package_collect", "package_inspect", "package_install"):
                    result = self.run_step(workflow, step)
                    self.assertEqual(result.returncode, 0, result)
                self.assertEqual(output.read_text(), "source_package=renamed-source\n")
                files = [arg for arg in args.read_text().splitlines() if arg.endswith(".deb")]
                self.assertEqual(files, ["./artifact/" + name for name in debs])
                (self.root / "out" / debs[-1]).unlink()
                result = self.run_step(workflow, "package_inspect")
                self.assertNotEqual(result.returncode, 0, result)
                self.assertIn("desktop-doc", result.stderr)

    def test_install_gate_checks_reports_inventory_and_runtime_paths(self):
        (self.root / "artifact").mkdir()
        (self.root / "artifact/packages.txt").write_text("desktop\ndesktop-data\n")
        payload = self.root / "dtwm"
        payload.touch()
        self.stub("dpkg-query", "exit 0")
        self.stub("dpkg", '''
case "$1" in
    --audit) exit 0 ;;
    --verify) [ "$2,$3" = desktop,desktop-data ] || exit 7; printf '%s' "$VERIFY_REPORT" ;;
    -L)
        [ "$2,$3" = desktop,desktop-data ] || exit 8
        if [ "$FAIL_INVENTORY" = yes ]; then exit 5; fi
        printf '%s\\n' "$PAYLOAD"
        if [ "$EXTRA_PATH" ]; then printf '%s\\n' "$EXTRA_PATH"; fi
        ;;
    *) exit 2 ;;
esac
''')
        self.stub("file", "echo 'ELF 64-bit test binary'")
        self.stub("readelf", "printf '%s\\n' \"$DYNAMIC\"")
        baseline = {
            "VERIFY_REPORT": "",
            "FAIL_INVENTORY": "no",
            "EXTRA_PATH": "",
            "PAYLOAD": str(payload),
            "DYNAMIC": "0x000000000000001d (RUNPATH) Library runpath: [$ORIGIN/../lib:/opt/motif/lib]",
        }
        cases = [
            ({}, ""),
            ({"VERIFY_REPORT": "??5??????   /usr/bin/dtwm"}, "reported differences"),
            ({"EXTRA_PATH": str(self.root / "missing-dtterm")}, "missing packaged path"),
            ({"FAIL_INVENTORY": "yes"}, ""),
            ({"DYNAMIC": f"0x000000000000000f (RPATH) Library rpath: [/usr/lib:{self.root}/build/lib]"},
             "build directory in runtime search path"),
        ]
        for workflow in PACKAGE_WORKFLOWS:
            for index, (changes, error) in enumerate(cases):
                with self.subTest(workflow=workflow.name, case=index):
                    self.env.update(baseline | changes)
                    result = self.run_step(workflow, "package_verify")
                    if index == 0:
                        self.assertEqual(result.returncode, 0, result)
                    else:
                        self.assertNotEqual(result.returncode, 0, result)
                        self.assertIn(error, result.stderr)


if __name__ == "__main__":
    unittest.main()
