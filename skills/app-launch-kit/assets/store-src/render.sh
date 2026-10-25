#!/bin/bash
# Renders Play listing cards from cropped device captures.
# Usage: render.sh [--allow-missing] <raw-capture-dir> <out-dir>
# A card whose capture is not in <raw-capture-dir> (or an icon with no icon.png) is reported
# and the run exits 1 after everything else renders, so a hole in the screenshot set never
# passes as success. --allow-missing turns those into skips: use it for the smoke render
# before captures exist (SKILL.md step 1), never for the final set.
# Edit the card list below: card <out> <raw.png> "<title|line2>" "<sub>" <device-width>
# Copy rule: titles, subs and chips are feature labels. No price, promo, ranking, award or call-to-action
# wording on them (Play's asset guidance; term table: references/play-specs.md § 2.1 at the plugin root).
# Gate before rendering: <plugin>/skills/app-launch-kit/scripts/lint-cards.py <this directory>
# Chrome: $CHROME, then $CHROME_PATH, then PATH (google-chrome, chromium, ...), then the
# macOS app bundle via Spotlight. Icon: Pillow, else ImageMagick. scripts/doctor.sh checks both.
set -euo pipefail
ALLOW_MISSING=0
if [ "${1:-}" = --allow-missing ]; then ALLOW_MISSING=1; shift; fi
SRC="$(cd "$(dirname "$0")" && pwd)"; RAW="$(cd "${1:?raw dir}" && pwd)"; OUT="${2:?out dir}"
find_chrome() {
  local v c app exe
  for v in CHROME CHROME_PATH; do c="${!v:-}"; [ -n "$c" ] || continue
    command -v "$c" && return; echo "$v=$c is not an executable" >&2; return 1; done
  for c in google-chrome google-chrome-stable chromium chromium-browser chrome; do command -v "$c" && return; done
  [ "$(uname)" = Darwin ] || return 1
  for c in com.google.Chrome org.chromium.Chromium; do
    while IFS= read -r app; do [ -n "$app" ] || continue
      exe="$(defaults read "$app/Contents/Info" CFBundleExecutable 2>/dev/null)" || continue
      [ -x "$app/Contents/MacOS/$exe" ] && { echo "$app/Contents/MacOS/$exe"; return; }
    done < <(mdfind "kMDItemCFBundleIdentifier == '$c'" 2>/dev/null)
  done; return 1
}
CHROME="$(find_chrome)" || { echo "Chrome not found: set CHROME=/path/to/chrome or put google-chrome/chromium on PATH" >&2; exit 1; }
mkdir -p "$OUT"
MISSING=()
# missing <out> <absent path>: skip under --allow-missing, otherwise record it for the final exit 1.
missing() {
  if [ "$ALLOW_MISSING" = 1 ]; then echo "skip $1 — no $2"; else echo "MISSING $1 — no $2" >&2; MISSING+=("$1 needs $2"); fi
}
enc() { python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$1"; }
# --virtual-time-budget lets the Google Font land before the shot.
shot() { "$CHROME" --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files --virtual-time-budget=4000 --window-size="$1" --screenshot="$2" "$3" 2>/dev/null; }
card() { [ -f "$RAW/$2" ] || { missing "$1" "$RAW/$2"; return; }
  shot 1080,1920 "$OUT/$1" "file://$SRC/frame.html?img=file://$RAW/$2&dw=$5&title=$(enc "$3")&sub=$(enc "$4")"; }
text() { shot 1080,1920 "$OUT/$1" "file://$SRC/card.html?title=$(enc "$2")&sub=$(enc "$3")&chip=$(enc "$4")"; }
# Play icon: 512x512, 32-bit PNG with alpha (references/play-specs.md § App icon). Scales the
# long edge to 512, up or down, with the aspect kept, so a square source comes out exactly 512x512.
icon512() {
  if python3 -c 'import PIL' 2>/dev/null; then
    python3 - "$1" "$2" <<'PY'
import sys; from PIL import Image, ImageOps
im = ImageOps.contain(Image.open(sys.argv[1]).convert("RGBA"), (512, 512), Image.LANCZOS); im.save(sys.argv[2])
print(f"{sys.argv[2]} {im.width}x{im.height}")
PY
  elif command -v magick >/dev/null; then magick "$1" -resize 512x512 "PNG32:$2"
  elif command -v convert >/dev/null; then convert "$1" -resize 512x512 "PNG32:$2"
  else echo "icon: install Pillow (pip install pillow) or ImageMagick" >&2; return 1; fi
}

# ---- phone (Play hard rule: 2 in total to publish, up to 8 per type, each side 320-3840px, long edge <= 2x short; 9:16 at >=1080px is the
#      large-format recommendation, not a requirement. Source rows: references/play-specs.md at the plugin root) ----
card phone-1-home.png   home.png   "Headline|two lines" "Sub-claim under 60 chars" 640
card phone-2-x.png      x.png      "Headline"           "Sub-claim"                640
text phone-8-claim.png "WORKS|OFFLINE" "No account needed" "ON-DEVICE"
# ---- tablet 7"/10" (optional on Play; reuse phone captures, wider device) ----
card tablet7-1-home.png home.png "Headline" "Built for big screens too" 760
for f in 1-home; do [ -f "$OUT/tablet7-$f.png" ] && cp "$OUT/tablet7-$f.png" "$OUT/tablet10-$f.png"; done
shot 1024,500 "$OUT/feature-graphic.png" "file://$SRC/feature.html"
shot 1080,1920 "$OUT/endcard.png" "file://$SRC/endcard.html"
if [ -f "$SRC/icon.png" ]; then icon512 "$SRC/icon.png" "$OUT/app_icon-512.png"; else missing app_icon-512.png "$SRC/icon.png"; fi
if [ "${#MISSING[@]}" -gt 0 ]; then
  echo "render.sh: ${#MISSING[@]} asset(s) not rendered. Capture or copy them and rerun; pass --allow-missing only for a smoke render." >&2
  printf '  %s\n' "${MISSING[@]}" >&2
  exit 1
fi
echo "rendered into $OUT"
