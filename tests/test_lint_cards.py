"""Tests for skills/app-launch-kit/scripts/lint-cards.py.

Run from the repo root: python3 -m unittest discover -s tests
The --measure cases need Chrome and skip without it.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "app-launch-kit" / "scripts" / "lint-cards.py"
STORE_SRC = ROOT / "skills" / "app-launch-kit" / "assets" / "store-src"
SPECS = ROOT / "references" / "play-specs.md"

# The example card that issue #4 reported; the lint must reject it.
OLD_EXAMPLE = 'text phone-8-claim.png "100%|OFFLINE" "No account. No cloud." "FREE FOREVER"'


def load_module():
    spec = importlib.util.spec_from_file_location("lint_cards", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look the module up by name
    spec.loader.exec_module(module)
    return module


lint = load_module()


def run_main(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = lint.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def chrome_available() -> bool:
    try:
        lint.find_chrome()
    except lint.LintError:
        return False
    return True


class TermTableTests(unittest.TestCase):
    def test_google_named_terms_load_from_play_specs(self):
        terms = {term.text: term for term in lint.load_terms(SPECS)}
        for word in ("best", "#1", "top", "new", "million downloads", "free", "discount", "sale",
                     "download now", "install now", "play now", "try now"):
            with self.subTest(word=word):
                self.assertIn(word, terms)
                self.assertEqual(terms[word].named_by, "Google")

    def test_every_term_sits_in_one_of_googles_three_categories(self):
        for term in lint.load_terms(SPECS):
            with self.subTest(term=term.text):
                self.assertIn(term.category, {"ranking / accolade", "price / promo", "call to action"})

    def test_missing_block_is_a_configuration_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            specs = Path(tmp, "specs.md")
            specs.write_text("# no table here\n")
            with self.assertRaises(lint.LintError):
                lint.load_terms(specs)

    def test_empty_block_is_a_configuration_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            specs = Path(tmp, "specs.md")
            specs.write_text(f"{lint.TERMS_START}\n| Term | Category | Named by |\n|---|---|---|\n{lint.TERMS_END}\n")
            with self.assertRaises(lint.LintError):
                lint.load_terms(specs)


class MatchingTests(unittest.TestCase):
    CASES = [
        ("FREE FOREVER", "free", True),
        ("Free.", "free", True),
        ("Ad free focus", "free", True),
        ("AD-FREE FOCUS", "free", False),
        ("freedom", "free", False),
        ("#1 habit tracker", "#1", True),
        ("#10 on the list", "#1", False),
        ("Download  now!", "download now", True),
        ("Downloads folder", "download now", False),
        ("What's new", "new", True),
        ("Newsletter digest", "new", False),
        ("50% off today", "% off", True),
        ("100% OFFLINE", "% off", False),
        ("Editor’s Choice", "editor's choice", True),
        ("The bestiary", "best", False),
        ("Top up your balance", "top", True),
        ("Award-winning design", "award-winning", True),
        ("No. 1 in Finance", "no. 1", True),
        ("DOWNLOAD|NOW", "download now", True),
        ("GET THE|APP", "get the app", True),
    ]

    def test_whole_word_case_insensitive_hyphen_aware(self):
        for text, word, expected in self.CASES:
            with self.subTest(text=text, term=word):
                term = lint.Term(word, "x", "y", lint.term_pattern(word))
                self.assertEqual(term.hits(text), expected)


class RenderShTests(unittest.TestCase):
    def snippets(self, body: str):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "render.sh")
            path.write_text(body)
            return lint.render_sh_snippets(path, body.splitlines())

    def test_extracts_title_sub_and_chip_but_not_definitions_or_comments(self):
        body = (
            "card() { :; }\ntext() { :; }\n"
            '# text phone-9.png "commented" "out" "FREE"\n'
            'card phone-1.png home.png "Headline|two" "Sub-claim" 640\n'
            '  text phone-8.png "WORKS|OFFLINE" "No account" "ON-DEVICE"\n'
        )
        snippets, cards = self.snippets(body)
        self.assertEqual(
            [(s.line, s.kind, s.text) for s in snippets],
            [(4, "title", "Headline|two"), (4, "sub", "Sub-claim"),
             (5, "title", "WORKS|OFFLINE"), (5, "sub", "No account"), (5, "chip", "ON-DEVICE")],
        )
        self.assertEqual([(c.out, c.title, c.sub) for c in cards], [("phone-1.png", "Headline|two", "Sub-claim")])

    def test_lint_allow_comment_applies_to_its_line_only(self):
        body = (
            'card a.png a.png "What\'s new" "Sub" 640  # lint-allow: new, top\n'
            'card b.png b.png "What\'s new" "Sub" 640\n'
        )
        snippets, _ = self.snippets(body)
        self.assertEqual(snippets[0].allowed, frozenset({"new", "top"}))
        self.assertEqual(snippets[2].allowed, frozenset())

    def test_malformed_card_line_is_a_configuration_error(self):
        with self.assertRaises(lint.LintError):
            self.snippets('card only-two.png "x"\n')


class HtmlTests(unittest.TestCase):
    HTML = """<link rel="stylesheet" href="shared.css">
<style>.b1 { top: 10px; } /* best */</style>
<div style="top:0" class="x">
<h1>APP NAME</h1><span class="sticker">FREE ON GOOGLE PLAY</span>
<!-- Install now is only a comment -->
</div>
<script>
const x = { top: 'top', chip: 'DOWNLOAD NOW' };
// ===================== CONTENT: edit this block =====================
const BRAND = { claimChip: 'FREE FOREVER', endChip: "ON GOOGLE PLAY" }; // 'BEST' in a comment
const WALL = [['Item', 'c1']];  // lint-allow: best
// ====================================================================
const y = 'SALE';
</script>"""

    def test_visible_text_and_content_block_strings_only(self):
        snippets = lint.html_snippets(Path("promo.html"), self.HTML.splitlines())
        seen = {(s.line, s.kind, s.text) for s in snippets}
        for expected in [(4, "text", "APP NAME"), (4, "text", "FREE ON GOOGLE PLAY"),
                         (10, "string", "FREE FOREVER"), (10, "string", "ON GOOGLE PLAY"), (11, "string", "Item")]:
            self.assertIn(expected, seen)
        texts = " | ".join(s.text for s in snippets)
        for hidden in ("top", "DOWNLOAD NOW", "SALE", "BEST", "Install now is only a comment", "10px"):
            self.assertNotIn(hidden, texts)
        allowed = {s.text: s.allowed for s in snippets}
        self.assertEqual(allowed["Item"], frozenset({"best"}))

    def test_br_and_inline_tags_join_one_chunk_but_block_tags_split(self):
        html = "<h1>Download<br>now</h1>\n<h2>Get the <b>app</b></h2>\n<div>Top</div><div>up</div>\n"
        chunks = [(s.line, s.text) for s in lint.html_snippets(Path("x.html"), html.splitlines())]
        self.assertEqual(chunks, [(1, "Download now"), (2, "Get the app"), (3, "Top"), (3, "up")])

    def test_text_on_the_line_after_its_tag_reports_its_own_line_and_allow(self):
        html = '<span class="sticker">\n  FREE ON GOOGLE PLAY <!-- lint-allow: free -->\n</span>\n'
        snippets = lint.html_snippets(Path("endcard.html"), html.splitlines())
        self.assertEqual([(s.line, s.text, s.allowed) for s in snippets],
                         [(2, "FREE ON GOOGLE PLAY", frozenset({"free"}))])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "endcard.html")
            path.write_text(html)
            code, out, _ = run_main(str(path))
        self.assertEqual(code, 0, out)


class CliTests(unittest.TestCase):
    def test_old_example_fails_and_names_the_line_and_term(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "render.sh")
            path.write_text("#!/bin/bash\n" + OLD_EXAMPLE + "\n")
            code, out, _ = run_main(str(path))
        self.assertEqual(code, 1)
        self.assertIn("render.sh:2: chip \"FREE FOREVER\" hits \"free\" (price / promo; named by Google)", out)
        self.assertIn("1 finding(s)", out)

    def test_shipped_templates_pass(self):
        code, out, err = run_main(str(STORE_SRC))
        self.assertEqual(code, 0, out + err)
        self.assertIn("lint-cards: ok", out)

    def test_default_path_is_the_bundled_store_src(self):
        code, out, err = run_main()
        self.assertEqual(code, 0, out + err)

    def test_directory_expands_to_render_sh_and_html_templates(self):
        code, out, _ = run_main(str(STORE_SRC))
        self.assertEqual(code, 0)
        html_count = len(list(STORE_SRC.glob("*.html")))
        self.assertIn(f"in {html_count + 1} file(s)", out)

    def test_global_allow_flag_silences_a_term(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "render.sh")
            path.write_text(OLD_EXAMPLE + "\n")
            code, _, _ = run_main(str(path), "--allow", "FREE")
        self.assertEqual(code, 0)

    def test_cta_split_across_title_lines_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "render.sh")
            path.write_text('text a.png "DOWNLOAD|NOW" "Sub" "Chip"\n')
            code, out, _ = run_main(str(path))
        self.assertEqual(code, 1)
        self.assertIn('title "DOWNLOAD|NOW" hits "download now"', out)

    @unittest.skipUnless(os.access("/usr/bin/false", os.X_OK), "needs /usr/bin/false")
    def test_chrome_failure_names_chrome_not_frame_html(self):
        with mock.patch.dict(os.environ, {"CHROME": "/usr/bin/false"}):
            code, _, err = run_main(str(STORE_SRC / "render.sh"), "--measure")
        self.assertEqual(code, 2)
        self.assertIn("Chrome exited 1 without a DOM", err)
        self.assertIn("/usr/bin/false --headless=new", err)
        self.assertNotIn("data-caption-pct", err)

    def test_html_template_finding_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "endcard.html")
            path.write_text('<span class="sticker">FREE ON GOOGLE PLAY</span>\n')
            code, out, _ = run_main(str(path))
        self.assertEqual(code, 1)
        self.assertIn('endcard.html:1: text "FREE ON GOOGLE PLAY" hits "free"', out)

    def test_missing_specs_exits_2(self):
        code, _, err = run_main(str(STORE_SRC), "--specs", "/nonexistent/play-specs.md")
        self.assertEqual(code, 2)
        self.assertIn("term table", err)

    def test_missing_path_exits_2(self):
        code, _, err = run_main("/nonexistent/store/src")
        self.assertEqual(code, 2)
        self.assertIn("no such file", err)

    def test_list_prints_the_terms(self):
        code, out, _ = run_main("--list")
        self.assertEqual(code, 0)
        self.assertIn("download now", out)


@unittest.skipUnless(chrome_available(), "Chrome not found; --measure needs it")
class MeasureTests(unittest.TestCase):
    def test_shipped_card_captions_stay_within_the_tagline_guideline(self):
        code, out, err = run_main(str(STORE_SRC / "render.sh"), "--measure")
        self.assertEqual(code, 0, out + err)
        self.assertRegex(out, r"ok   .*phone-1-home\.png covers \d+\.\d% of the image")

    def test_measure_waits_for_the_web_font(self):
        # 56 characters: two lines in the fallback font (20.4%), one line in the web font (18.2%).
        sub = "Every workout, meal and habit logged without an account."
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("frame.html", "shared.css"):
                shutil.copy(STORE_SRC / name, Path(tmp, name))
            path = Path(tmp, "render.sh")
            path.write_text(f'card p.png h.png "Headline|two lines" "{sub}" 640\n')
            code, out, err = run_main(str(path), "--measure")
        if "fallback font" in out + err:
            self.skipTest("the web font did not load, so the fallback wrap cannot be told apart")
        self.assertEqual(code, 0, out + err)
        self.assertRegex(out, r"covers 1\d\.\d% of the image")

    def test_oversized_caption_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("frame.html", "shared.css"):
                shutil.copy(STORE_SRC / name, Path(tmp, name))
            path = Path(tmp, "render.sh")
            path.write_text('card phone-1.png home.png "One|two|three|four|five|six" "Sub" 640\n')
            code, out, err = run_main(str(path), "--measure")
        self.assertEqual(code, 1, out + err)
        self.assertIn("over the 20% tagline guideline", out)


if __name__ == "__main__":
    unittest.main()
