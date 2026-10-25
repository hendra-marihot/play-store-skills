"""Guards for issue #3: no author-specific projects or vocabulary, no unconditional external tools."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
AUTHOR_SPECIFIC = re.compile(r"pocket_tools|rotmeter|kepleset|duit hemat", re.IGNORECASE)
EXTERNAL_TOOLS = ("android-16kb-compliant", "generate-social-content")


def text_files(root: Path):
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix in {".md", ".sh", ".py", ".mjs", ".html", ".css", ".json"}:
            yield path


class AuthorSpecificVocabulary(unittest.TestCase):
    def test_skills_carry_no_author_project_names_or_app_vocabulary(self):
        hits = [
            f"{path.relative_to(ROOT)}:{n}: {line.strip()}"
            for path in text_files(SKILLS)
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
            if AUTHOR_SPECIFIC.search(line)
        ]
        self.assertEqual(hits, [], "author-specific strings found:\n" + "\n".join(hits))


class ExternalTools(unittest.TestCase):
    def test_every_mention_of_an_external_tool_is_conditional(self):
        unconditional = []
        for path in text_files(SKILLS):
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if any(tool in line for tool in EXTERNAL_TOOLS) and not re.search(r"\bif\b.*\binstalled\b", line, re.IGNORECASE):
                    unconditional.append(f"{path.relative_to(ROOT)}:{n}: {line.strip()}")
        self.assertEqual(unconditional, [], "external tool referenced without 'if ... installed':\n" + "\n".join(unconditional))


if __name__ == "__main__":
    unittest.main()
