#!/bin/bash
# Checks every tool the app-launch-kit pipeline needs and names what is missing.
# Usage: doctor.sh        exit 0 = every required tool present, 1 = something missing
# Lookup order, identical to the scripts (details: references/pipeline.md § Requirements):
#   Chrome   $CHROME, $CHROME_PATH, PATH (google-chrome, google-chrome-stable, chromium,
#            chromium-browser, chrome), then the macOS app bundle via Spotlight
#   adb      PATH, then $ANDROID_HOME/platform-tools, then $ANDROID_SDK_ROOT/platform-tools
#   icon     Pillow, else ImageMagick (magick / convert)
#   voice    $VOICE_FILE, default ~/.claude/voice.md — optional
set -uo pipefail
MIN_NODE=22
MISSING=0
ok()   { printf 'ok       %-11s %s\n' "$1" "$2"; }
miss() { printf 'MISSING  %-11s %s\n' "$1" "$2"; MISSING=$((MISSING + 1)); }
info() { printf 'info     %-11s %s\n' "$1" "$2"; }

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

if CHROME_BIN="$(find_chrome)"; then
  ok chrome "$("$CHROME_BIN" --version 2>/dev/null | head -1 | sed 's/ *$//') ($CHROME_BIN)"
else
  miss chrome "set CHROME=/path/to/chrome, or install google-chrome / chromium on PATH"
fi

if command -v node >/dev/null; then
  NODE_V="$(node --version)"; NODE_MAJOR="${NODE_V#v}"; NODE_MAJOR="${NODE_MAJOR%%.*}"
  if [ "$NODE_MAJOR" -ge "$MIN_NODE" ] 2>/dev/null; then ok node "$NODE_V ($(command -v node))"
  else miss node "found $NODE_V, need $MIN_NODE+ (global WebSocket for record.mjs)"; fi
else miss node "install Node $MIN_NODE+"; fi

if command -v ffmpeg >/dev/null; then
  FF_V="$(ffmpeg -version 2>/dev/null | head -1 | cut -d' ' -f3)"
  if ffmpeg -hide_banner -encoders 2>/dev/null | grep -q ' libx264 '; then ok ffmpeg "$FF_V with libx264 ($(command -v ffmpeg))"
  else miss ffmpeg "found $FF_V without the libx264 encoder; build-promo.sh needs it"; fi
else miss ffmpeg "install ffmpeg (with libx264)"; fi
if command -v ffprobe >/dev/null; then ok ffprobe "$(command -v ffprobe)"; else miss ffprobe "ships with ffmpeg; build-promo.sh reads the duration with it"; fi
if command -v bc >/dev/null; then ok bc "$(command -v bc)"; else miss bc "install bc (build-promo.sh fade timing)"; fi

if command -v python3 >/dev/null; then
  ok python3 "$(python3 --version 2>&1 | cut -d' ' -f2) ($(command -v python3))"
  if PIL_V="$(python3 -c 'import PIL; print(PIL.__version__)' 2>/dev/null)"; then ok pillow "$PIL_V"
  else miss pillow "pip install pillow (crop.py and the 512 px icon use it)"; fi
else
  miss python3 "install Python 3"; miss pillow "pip install pillow (crop.py and the 512 px icon use it)"
fi
if command -v magick >/dev/null; then info imagemagick "$(magick -version | head -1 | cut -d' ' -f3) — icon fallback when Pillow is absent"
elif command -v convert >/dev/null; then info imagemagick "$(convert -version | head -1 | cut -d' ' -f3) — icon fallback when Pillow is absent"
else info imagemagick "not found — optional, icon falls back to it without Pillow"; fi

SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
[ -n "$SDK" ] && export PATH="$PATH:$SDK/platform-tools"
if command -v adb >/dev/null; then
  ok adb "$(adb version 2>/dev/null | head -1 | cut -d' ' -f5) ($(command -v adb))"
  DEVICES="$(adb devices 2>/dev/null | awk 'NR > 1 && $2 == "device"' | wc -l | tr -d ' ')"
  if [ "$DEVICES" -gt 0 ]; then info devices "$DEVICES attached"; else info devices "none attached — capture.sh needs a running emulator or device"; fi
else
  miss adb "put platform-tools on PATH, or set ANDROID_HOME (or ANDROID_SDK_ROOT) to the SDK"
fi

VOICE="${VOICE_FILE:-$HOME/.claude/voice.md}"
if [ -f "$VOICE" ]; then info voice "$VOICE"; else info voice "none at $VOICE — optional, set VOICE_FILE to use one"; fi

if [ "$MISSING" -gt 0 ]; then echo "$MISSING missing"; exit 1; fi
echo "all required tools present"
