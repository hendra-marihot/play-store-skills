#!/usr/bin/env python3
"""Fail on card copy that Google Play's asset guidance bars.

Checks the wording the launch kit puts on screenshots, the feature graphic and the
listing video against the term table in references/play-specs.md § 2.1: the rows
between <!-- lint-terms:start --> and <!-- lint-terms:end -->. Google bars ranking,
award, testimonial, price, promo and call-to-action copy there; the kit treats that
list as a gate, so any hit exits non-zero.

Usage: lint-cards.py [PATH ...] [--specs FILE] [--allow TERM]... [--measure] [--list]

  PATH       a store/src directory, a render.sh, or an .html template. A directory
             expands to its render.sh plus every .html file in it. With no PATH the
             kit's bundled assets/store-src is checked.
  --specs    play-specs.md holding the term table. Default: the plugin's
             references/play-specs.md; $PLAY_SPECS overrides the default.
  --allow    skip one term everywhere (repeatable). For one line only, append a
             comment `lint-allow: term, term` after `#`, `//` or inside `<!-- -->`.
  --measure  render each `card` line's caption in headless Chrome and fail when it
             covers more than 20% of the 1080x1920 image (Play's tagline guideline).
             Chrome lookup matches render.sh: $CHROME, $CHROME_PATH, PATH, then the
             macOS app bundle. `text` cards are all caption by design: not measured.
  --list     print the loaded terms and exit.

What is scanned
  render.sh  every `card <out> <raw.png> "<title>" "<sub>" <dw>` line and every
             `text <out> "<title>" "<sub>" "<chip>"` line
  *.html     visible text: not <style>, <script> or attribute values. Plus string
             literals inside a `// ===== CONTENT ...` block, which ends at the next
             `// =====` line (promo.html's BRAND, SHOTS and WALL).

Exit codes: 0 clean, 1 findings, 2 usage or configuration error.
"""
from __future__ import annotations

import argparse
import html.parser
import os
import re
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
DEFAULT_SPECS = HERE.parents[2] / "references" / "play-specs.md"
DEFAULT_SRC = HERE.parent / "assets" / "store-src"
TERMS_START = "<!-- lint-terms:start -->"
TERMS_END = "<!-- lint-terms:end -->"
TAGLINE_MAX_PCT = 20.0
CANVAS = "1080,1920"
CHROME_NAMES = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome")
CHROME_BUNDLES = ("com.google.Chrome", "org.chromium.Chromium")
ALLOW_RE = re.compile(r"lint-allow:\s*(.*?)\s*(?:-->|$)", re.IGNORECASE)
CONTENT_START_RE = re.compile(r"^\s*//\s*=+\s*CONTENT\b", re.IGNORECASE)
CONTENT_END_RE = re.compile(r"^\s*//\s*=+\s*(END\b.*)?$", re.IGNORECASE)
JS_TOKEN_RE = re.compile(r"""'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"|//""")
CAPTION_PCT_RE = re.compile(r'data-caption-pct="([\d.]+)"')
CAPTION_FONT_RE = re.compile(r'data-caption-font="(\w+)"')
# Curly apostrophes read as straight ones, and a "|" line break reads as a space, so "DOWNLOAD|NOW" is still a CTA.
NORMALISE = str.maketrans({"\u2018": "'", "\u2019": "'", "|": " "})


class LintError(Exception):
    """A problem with the inputs or configuration, not with the copy."""


@dataclass(frozen=True)
class Term:
    text: str
    category: str
    named_by: str
    pattern: re.Pattern[str]

    def hits(self, text: str) -> bool:
        return self.pattern.search(text.translate(NORMALISE)) is not None


@dataclass(frozen=True)
class Snippet:
    path: Path
    line: int
    kind: str  # title, sub, chip, text or string
    text: str
    allowed: frozenset[str] = frozenset()


@dataclass(frozen=True)
class CardLine:
    path: Path
    line: int
    out: str
    title: str
    sub: str


def term_pattern(term: str) -> re.Pattern[str]:
    """Whole-word, case-insensitive. A hyphen joins a word, so "ad-free" does not hit
    "free" while "FREE FOREVER" does. Spaces in a term match any run of whitespace."""
    body = r"\s*".join(re.escape(part) for part in term.split())
    lead = r"(?<![\w-])" if term[0].isalnum() else ""
    tail = r"(?![\w-])" if term[-1].isalnum() else ""
    return re.compile(lead + body + tail, re.IGNORECASE)


def load_terms(specs: Path) -> list[Term]:
    try:
        text = specs.read_text(encoding="utf-8")
    except OSError as exc:
        raise LintError(f"cannot read the term table: {exc}") from exc
    start, end = text.find(TERMS_START), text.find(TERMS_END)
    if start < 0 or end < start:
        raise LintError(f"{specs}: no {TERMS_START} ... {TERMS_END} block")
    terms: list[Term] = []
    for row in text[start + len(TERMS_START):end].splitlines():
        cells = [cell.strip().strip("`").strip() for cell in row.strip().strip("|").split("|")]
        if len(cells) < 3 or not cells[0] or cells[0].lower() == "term" or set(cells[0]) <= {"-", ":"}:
            continue
        terms.append(Term(cells[0].lower(), cells[1], cells[2], term_pattern(cells[0])))
    if not terms:
        raise LintError(f"{specs}: the lint-terms block has no rows")
    return terms


def allowed_terms(raw_line: str) -> frozenset[str]:
    match = ALLOW_RE.search(raw_line)
    if not match:
        return frozenset()
    return frozenset(term.strip().lower() for term in match.group(1).split(",") if term.strip())


def render_sh_snippets(path: Path, lines: list[str]) -> tuple[list[Snippet], list[CardLine]]:
    snippets: list[Snippet] = []
    cards: list[CardLine] = []
    for number, raw in enumerate(lines, 1):
        stripped = raw.lstrip()
        if not stripped.startswith(("card ", "text ")):
            continue
        try:
            argv = shlex.split(stripped, comments=True)
        except ValueError as exc:
            raise LintError(f"{path}:{number}: cannot parse: {exc}") from exc
        if argv[0] == "card" and len(argv) >= 5:
            fields = {"title": argv[3], "sub": argv[4]}
            cards.append(CardLine(path, number, argv[1], argv[3], argv[4]))
        elif argv[0] == "text" and len(argv) >= 5:
            fields = {"title": argv[2], "sub": argv[3], "chip": argv[4]}
        else:
            raise LintError(
                f"{path}:{number}: expected `card <out> <raw.png> <title> <sub> <dw>` "
                "or `text <out> <title> <sub> <chip>`"
            )
        allowed = allowed_terms(raw)
        snippets.extend(Snippet(path, number, kind, value, allowed) for kind, value in fields.items())
    return snippets, cards


class VisibleText(html.parser.HTMLParser):
    """Visible text outside <style> and <script>, one chunk per block, with the line
    the text starts on. <br> and inline tags join their neighbours into one chunk, so
    "Download<br>now" is still a CTA; any other tag ends the chunk."""

    HIDDEN = {"style", "script"}
    INLINE = {"br", "b", "i", "em", "strong", "span", "small", "sup", "sub", "u", "mark"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.hidden = 0
        self.chunks: list[tuple[int, str]] = []
        self.pieces: list[str] = []
        self.piece_line = 0

    def flush(self) -> None:
        text = " ".join(self.pieces)
        if text:
            self.chunks.append((self.piece_line, text))
        self.pieces = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.INLINE:
            return
        self.flush()
        if tag in self.HIDDEN:
            self.hidden += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in self.INLINE:
            return
        self.flush()
        if tag in self.HIDDEN and self.hidden:
            self.hidden -= 1

    def handle_data(self, data: str) -> None:
        text = " ".join(data.split())
        if not text or self.hidden:
            return
        if not self.pieces:  # a chunk starts on the line of its first visible character, not of its tag
            self.piece_line = self.getpos()[0] + data[: len(data) - len(data.lstrip())].count("\n")
        self.pieces.append(text)

    def close(self) -> None:
        super().close()
        self.flush()


def content_block_snippets(path: Path, lines: list[str]) -> list[Snippet]:
    """String literals in a `// ===== CONTENT` block; `//` comments are skipped."""
    snippets: list[Snippet] = []
    inside = False
    for number, raw in enumerate(lines, 1):
        if not inside:
            inside = CONTENT_START_RE.match(raw) is not None
            continue
        if CONTENT_END_RE.match(raw):
            break
        allowed = allowed_terms(raw)
        for match in JS_TOKEN_RE.finditer(raw):
            if match.group(0) == "//":
                break
            literal = match.group(1) if match.group(1) is not None else match.group(2)
            if literal.strip():
                snippets.append(Snippet(path, number, "string", literal, allowed))
    return snippets


def html_snippets(path: Path, lines: list[str]) -> list[Snippet]:
    parser = VisibleText()
    parser.feed("\n".join(lines))
    parser.close()
    snippets = [Snippet(path, line, "text", text, allowed_terms(lines[line - 1])) for line, text in parser.chunks]
    snippets.extend(content_block_snippets(path, lines))
    return snippets


def snippets_of(path: Path) -> tuple[list[Snippet], list[CardLine]]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise LintError(f"cannot read {path}: {exc}") from exc
    if path.suffix in (".html", ".htm"):
        return html_snippets(path, lines), []
    if path.suffix == ".sh":
        return render_sh_snippets(path, lines)
    raise LintError(f"{path}: expected render.sh or an .html template")


def expand(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            if (path / "render.sh").is_file():
                files.append(path / "render.sh")
            files.extend(sorted(path.glob("*.html")))
        elif path.is_file():
            files.append(path)
        else:
            raise LintError(f"{path}: no such file or directory")
    if not files:
        raise LintError("nothing to lint: no render.sh or .html file found")
    return files


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(Path.cwd()))
    except ValueError:
        return str(path)


def findings_for(snippet: Snippet, terms: list[Term], allow: frozenset[str]) -> list[str]:
    return [
        f'{rel(snippet.path)}:{snippet.line}: {snippet.kind} "{snippet.text}" hits "{term.text}" '
        f"({term.category}; named by {term.named_by})"
        for term in terms
        if term.text not in allow and term.text not in snippet.allowed and term.hits(snippet.text)
    ]


def run(argv: list[str]) -> str:
    try:
        return subprocess.run(argv, capture_output=True, text=True, timeout=90).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def find_chrome() -> str:
    """Same lookup order as render.sh and doctor.sh."""
    for var in ("CHROME", "CHROME_PATH"):
        value = os.environ.get(var)
        if not value:
            continue
        found = shutil.which(value)
        if found:
            return found
        raise LintError(f"{var}={value} is not an executable")
    for name in CHROME_NAMES:
        found = shutil.which(name)
        if found:
            return found
    if sys.platform == "darwin":
        for bundle in CHROME_BUNDLES:
            for app in run(["mdfind", f"kMDItemCFBundleIdentifier == '{bundle}'"]).splitlines():
                exe = run(["defaults", "read", f"{app}/Contents/Info", "CFBundleExecutable"]).strip()
                candidate = Path(app, "Contents", "MacOS", exe)
                if exe and os.access(candidate, os.X_OK):
                    return str(candidate)
    raise LintError("Chrome not found for --measure: set CHROME=/path/to/chrome or put google-chrome/chromium on PATH")


def render_dom(chrome: str, url: str) -> str:
    """The DOM of a page after headless Chrome ran it; a Chrome failure names the command."""
    # No --allow-file-access-from-files: the page needs no file:// reads, and the title comes from user input.
    argv = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--virtual-time-budget=4000", f"--window-size={CANVAS}", "--dump-dom", url]
    try:
        proc = subprocess.run(argv, capture_output=True, text=True, timeout=90)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise LintError(f"Chrome did not run for --measure ({exc}): {shlex.join(argv)}") from exc
    if proc.returncode != 0 or not proc.stdout.strip():
        tail = "\n".join(proc.stderr.strip().splitlines()[-5:])
        raise LintError(f"Chrome exited {proc.returncode} without a DOM for --measure: {shlex.join(argv)}\n{tail}")
    return proc.stdout


def caption_pct(chrome: str, frame: Path, card: CardLine) -> tuple[float, str]:
    """The caption's share of the image, and the font that measured it: webfont, fallback or unknown."""
    dom = render_dom(chrome, f"file://{frame}?title={quote(card.title)}&sub={quote(card.sub)}")
    match = CAPTION_PCT_RE.search(dom)
    if not match:
        raise LintError(f"{frame}: the rendered DOM has no data-caption-pct; the kit's frame.html sets it")
    font = CAPTION_FONT_RE.search(dom)
    return float(match.group(1)), (font.group(1) if font else "unknown")


def measure_findings(cards: list[CardLine]) -> list[str]:
    if not cards:
        return []
    chrome = find_chrome()
    findings: list[str] = []
    for card in cards:
        frame = (card.path.parent / "frame.html").resolve()  # file:// needs an absolute path
        if not frame.is_file():
            raise LintError(f"{frame}: missing; --measure renders card captions with it")
        pct, font = caption_pct(chrome, frame, card)
        where = f"{rel(card.path)}:{card.line}: caption of {card.out} covers {pct:.1f}% of the image"
        if font == "fallback":
            where += " (fallback font: the web font did not load, so wrapping may differ from the render)"
        if pct > TAGLINE_MAX_PCT:
            findings.append(f"{where} (over the {TAGLINE_MAX_PCT:g}% tagline guideline)")
        else:
            print(f"ok   {where}")
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="lint-cards.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("paths", nargs="*", type=Path, help="store/src dir, render.sh or .html (default: bundled templates)")
    parser.add_argument("--specs", type=Path, default=Path(os.environ.get("PLAY_SPECS", DEFAULT_SPECS)))
    parser.add_argument("--allow", action="append", default=[], metavar="TERM")
    parser.add_argument("--measure", action="store_true")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args(argv)

    findings: list[str] = []
    checked = 0
    try:
        terms = load_terms(args.specs)
        if args.list:
            for term in terms:
                print(f"{term.text:<20} {term.category:<20} {term.named_by}")
            return 0
        files = expand(args.paths or [DEFAULT_SRC])
        allow = frozenset(term.lower() for term in args.allow)
        cards: list[CardLine] = []
        for path in files:
            snippets, file_cards = snippets_of(path)
            cards.extend(file_cards)
            checked += len(snippets)
            for snippet in snippets:
                findings.extend(findings_for(snippet, terms, allow))
        if args.measure:
            findings.extend(measure_findings(cards))
    except LintError as exc:
        print(f"lint-cards: {exc}", file=sys.stderr)
        return 2

    for finding in findings:
        print(finding)
    if findings:
        print(f"lint-cards: {len(findings)} finding(s) in {len(files)} file(s); term table: {rel(args.specs)}")
        return 1
    print(f"lint-cards: ok ({checked} strings in {len(files)} file(s) checked against {len(terms)} terms)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
