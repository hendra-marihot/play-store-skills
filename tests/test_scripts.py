"""Syntax checks for every shell and Python script bundled with the skills."""
import py_compile
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"


class ShellScripts(unittest.TestCase):
    def test_every_shell_script_parses(self):
        for script in sorted(SKILLS.rglob("*.sh")):
            with self.subTest(script=script.relative_to(ROOT)):
                result = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_every_shell_script_is_executable(self):
        for script in sorted(SKILLS.rglob("*.sh")):
            with self.subTest(script=script.relative_to(ROOT)):
                self.assertTrue(script.stat().st_mode & 0o111, f"{script} is not executable")


class PythonScripts(unittest.TestCase):
    def test_every_python_script_compiles(self):
        for script in sorted(SKILLS.rglob("*.py")):
            with self.subTest(script=script.relative_to(ROOT)):
                py_compile.compile(str(script), doraise=True)


if __name__ == "__main__":
    unittest.main()
