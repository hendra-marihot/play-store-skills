"""Runs the 16 KB page-size check from the release checklist template against fake libraries.

Regression test for the PR #8 review finding: the loop printed `ok` when no readelf
was installed or when readelf failed on a file, because nothing distinguished
"no LOAD line was unaligned" from "no LOAD line was seen".
"""
import os
import re
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "skills" / "app-launch-kit" / "references" / "release-checklist-template.md"

FAKE_READELF = """#!/bin/bash
# Stand-in for llvm-readelf -lW <file>: canned program headers keyed on the file name.
case "$2" in
  *good.so)   printf '  LOAD  0x0 0x0 0x0 0x1 0x1 R   0x4000\\n  LOAD  0x0 0x0 0x0 0x1 0x1 R E 0x4000\\n' ;;
  *bad.so)    printf '  LOAD  0x0 0x0 0x0 0x1 0x1 R   0x4000\\n  LOAD  0x0 0x0 0x0 0x1 0x1 R E 0x1000\\n' ;;
  *)          echo "error: not an object file" >&2; exit 1 ;;
esac
"""


def checklist_block() -> str:
    """The bash block of the 16 KB item, without its unzip line (the test supplies LIB)."""
    text = TEMPLATE.read_text(encoding="utf-8")
    match = re.search(r"```bash\n(.*?)```", text, re.DOTALL)
    assert match and "LOAD" in match.group(1), "16 KB bash block not found in the template"
    lines = [line.strip() for line in match.group(1).splitlines() if "unzip" not in line]
    return "\n".join(lines) + "\n"


class SixteenKbCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        lib64 = base / "lib" / "base" / "lib" / "arm64-v8a"
        lib32 = base / "lib" / "base" / "lib" / "armeabi-v7a"
        lib64.mkdir(parents=True)
        lib32.mkdir(parents=True)
        for name in ("good.so", "bad.so", "broken.so"):
            (lib64 / name).write_bytes(b"\x7fELF")
        (lib32 / "bad.so").write_bytes(b"\x7fELF")
        self.lib = base / "lib"
        self.readelf = base / "readelf"
        self.readelf.write_text(FAKE_READELF)
        self.readelf.chmod(self.readelf.stat().st_mode | stat.S_IEXEC)

    def tearDown(self):
        self.tmp.cleanup()

    def run_check(self, env_overrides):
        script = f'LIB="{self.lib}"\n' + checklist_block()
        env = {**os.environ, **env_overrides}
        return subprocess.run(["bash", "-c", script], capture_output=True, text=True, env=env)

    def test_reports_each_64bit_library_by_outcome(self):
        result = self.run_check({"READELF": str(self.readelf)})
        lines = sorted(result.stdout.splitlines())
        self.assertEqual(
            lines,
            sorted([
                f"ok {self.lib}/base/lib/arm64-v8a/good.so",
                f"UNALIGNED 0x1000 {self.lib}/base/lib/arm64-v8a/bad.so",
                f"NO LOAD SEGMENTS (readelf failed?) {self.lib}/base/lib/arm64-v8a/broken.so",
            ]),
        )

    def test_32bit_libraries_are_not_checked(self):
        result = self.run_check({"READELF": str(self.readelf)})
        self.assertNotIn("armeabi-v7a", result.stdout)

    def test_missing_readelf_never_prints_ok(self):
        env = {"ANDROID_HOME": f"{self.tmp.name}/no-sdk", "HOME": f"{self.tmp.name}/no-home"}
        env.pop("READELF", None)
        result = self.run_check(env)
        self.assertNotIn("ok ", result.stdout)
        self.assertEqual(result.stdout.count("NO LOAD SEGMENTS"), 3)
        self.assertIn("no readelf found", result.stderr)


if __name__ == "__main__":
    unittest.main()
