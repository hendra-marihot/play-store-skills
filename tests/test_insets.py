"""Tests for skills/app-launch-kit/assets/store-src/insets.py (system-bar crop detection)."""
import importlib.util
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
INSETS_PY = ROOT / "skills" / "app-launch-kit" / "assets" / "store-src" / "insets.py"
SPEC = importlib.util.spec_from_file_location("insets", INSETS_PY)
insets = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(insets)

# Android 14+ (API 34+): hex id, bare type names.
NEW_FORMAT = """
  InsetsSourceProvider:
    mSource=InsetsSource: {7f7a0001 mType=statusBars mFrame=[0,0][1080,145] mVisible=true mFlags=[]}
  InsetsSourceProvider:
    mSource=InsetsSource: {7f7a0000 mType=navigationBars mFrame=[0,2337][1080,2400] mVisible=true mFlags=[]}
  InsetsSourceProvider:
    mSource=InsetsSource: {7f7a0002 mType=mandatorySystemGestures mFrame=[0,2304][1080,2400] mVisible=true mFlags=[]}
"""

# Android 11-13 (API 30-33): ITYPE_* names, comma separated.
OLD_FORMAT = """
  InsetsSource: {mType=ITYPE_STATUS_BAR, mFrame=[0,0][1080,136], mVisible=true, mInsetsRoundedCornerFrame=false}
  InsetsSource: {mType=ITYPE_NAVIGATION_BAR, mFrame=[0,2274][1080,2400], mVisible=true, mInsetsRoundedCornerFrame=false}
"""

# Android 16 (API 36), copied verbatim from `adb shell dumpsys window displays` on a
# 1080x2400 @ 420 dpi Pixel-class AVD: no `m` prefixes, flags and hints appended.
API36_FORMAT = """
        InsetsSource id=c2700000 type=statusBars frame=[0,0][1080,63] visible=true flags= sideHint=TOP boundingRects=null
        InsetsSource id=f760001 type=navigationBars frame=[0,2337][1080,2400] visible=true flags=SUPPRESS_SCRIM|ANIMATE_RESIZING sideHint=BOTTOM boundingRects=null
        mSource=InsetsSource id=f760001 type=navigationBars frame=[0,2337][1080,2400] visible=true flags=SUPPRESS_SCRIM|ANIMATE_RESIZING sideHint=BOTTOM boundingRects=null
        mSource=InsetsSource id=c2700000 type=statusBars frame=[0,0][1080,63] visible=true flags= sideHint=TOP boundingRects=null
"""


class BarHeights(unittest.TestCase):
    def test_new_format_reads_status_and_navigation_bar_heights(self):
        self.assertEqual(insets.insets(NEW_FORMAT, 420), (145, 63, []))

    def test_old_format_reads_status_and_navigation_bar_heights(self):
        self.assertEqual(insets.insets(OLD_FORMAT, 420), (136, 126, []))

    def test_api36_format_reads_status_and_navigation_bar_heights(self):
        self.assertEqual(insets.insets(API36_FORMAT, 420), (63, 63, []))

    def test_crlf_line_endings_from_adb_shell_are_tolerated(self):
        self.assertEqual(insets.insets(NEW_FORMAT.replace("\n", "\r\n"), 420), (145, 63, []))

    def test_empty_frames_are_skipped_in_favour_of_the_first_real_one(self):
        dump = (
            "InsetsSource: {1 mType=statusBars mFrame=[0,0][0,0] mVisible=false mFlags=[]}\n"
            "InsetsSource: {2 mType=statusBars mFrame=[0,0][1080,145] mVisible=true mFlags=[]}\n"
            "InsetsSource: {3 mType=navigationBars mFrame=[0,2337][1080,2400] mVisible=true mFlags=[]}\n"
        )
        self.assertEqual(insets.insets(dump, 420), (145, 63, []))

    def test_control_lines_without_a_frame_do_not_match(self):
        dump = "InsetsSourceControl: {ITYPE_STATUS_BAR mSurfacePosition=Point(0, 0) mInsetsHint=Insets{left=0, top=136, right=0, bottom=0}}\n"
        top, bottom, warnings = insets.insets(dump, 420)
        self.assertEqual((top, bottom), (100, 70))
        self.assertEqual(len(warnings), 2)


class Fallbacks(unittest.TestCase):
    def test_no_match_scales_the_420dpi_reference_margins_by_density(self):
        self.assertEqual(insets.insets("", 420)[:2], (100, 70))
        self.assertEqual(insets.insets("", 560)[:2], (133, 93))
        self.assertEqual(insets.insets("", 320)[:2], (76, 53))

    def test_no_match_warns_once_per_missing_bar(self):
        _, _, warnings = insets.insets("", 420)
        self.assertEqual(len(warnings), 2)
        self.assertIn("status bar", warnings[0])
        self.assertIn("navigation bar", warnings[1])

    def test_only_the_missing_bar_falls_back(self):
        dump = "InsetsSource: {1 mType=statusBars mFrame=[0,0][1080,145] mVisible=true mFlags=[]}\n"
        top, bottom, warnings = insets.insets(dump, 420)
        self.assertEqual((top, bottom), (145, 70))
        self.assertEqual(len(warnings), 1)
        self.assertIn("navigation bar", warnings[0])

    def test_side_navigation_bar_in_landscape_is_not_a_bottom_margin(self):
        dump = (
            "InsetsSource: {1 mType=statusBars mFrame=[0,0][2400,100] mVisible=true mFlags=[]}\n"
            "InsetsSource: {2 mType=navigationBars mFrame=[2274,0][2400,1080] mVisible=true mFlags=[]}\n"
        )
        top, bottom, warnings = insets.insets(dump, 420)
        self.assertEqual((top, bottom), (100, 70))
        self.assertEqual(len(warnings), 1)


class CommandLine(unittest.TestCase):
    def run_main(self, stdin_text, argv):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch("sys.stdin", io.StringIO(stdin_text)), redirect_stdout(out), redirect_stderr(err):
            status = insets.main(argv)
        return status, out.getvalue(), err.getvalue()

    def test_prints_top_and_bottom_on_one_line(self):
        status, out, err = self.run_main(NEW_FORMAT, ["--density", "420"])
        self.assertEqual((status, out, err), (0, "145 63\n", ""))

    def test_fallback_still_exits_zero_and_explains_on_stderr(self):
        status, out, err = self.run_main("", ["--density", "560"])
        self.assertEqual((status, out), (0, "133 93\n"))
        self.assertIn("CROP_TOP", err)

    def test_density_defaults_to_the_reference_density(self):
        status, out, _ = self.run_main("", [])
        self.assertEqual((status, out), (0, "100 70\n"))


if __name__ == "__main__":
    unittest.main()
