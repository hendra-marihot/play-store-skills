#!/bin/bash
# Drives the ad-free screenshot build on an Android emulator and captures one raw
# PNG per store card into <out-dir>, then strips the system bars.
#
# Usage: [CROP_TOP=<px>] [CROP_BOTTOM=<px>] capture.sh <out-dir>
#
# Edit: PKG, ACTIVITY and the flow block (one `shot <name>` per card with taps and
# swipes between; take a screencap and read pixel positions off it).
#
# Crop margins: the script reads the display size and density (`wm size`,
# `wm density`) and the status / navigation bar insets (`dumpsys window`, parsed
# by insets.py), prints them, and crops exactly those bands. When the insets
# cannot be read, insets.py scales the 100 / 70 px margins the templates were
# tuned on (420 dpi) by the density and says so. CROP_TOP / CROP_BOTTOM, in
# device pixels, override either. If the first contact sheet still shows the
# clock or the gesture pill, rerun with the overrides.
set -euo pipefail
OUT="${1:?out dir}"; mkdir -p "$OUT"
SRC="$(cd "$(dirname "$0")" && pwd)"
# adb: PATH first, then $ANDROID_HOME / $ANDROID_SDK_ROOT platform-tools. scripts/doctor.sh checks it.
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
[ -n "$SDK" ] && export PATH="$PATH:$SDK/platform-tools"
command -v adb >/dev/null || { echo "adb not found: put platform-tools on PATH or set ANDROID_HOME" >&2; exit 1; }
PKG=com.example.app; ACTIVITY=$PKG/.MainActivity

# ---- display geometry, in device pixels (an "Override" line wins over "Physical") ----
read -r W H <<< "$(adb shell wm size | tail -n 1 | sed -E 's/.*: *([0-9]+)x([0-9]+).*/\1 \2/')"
DENSITY="$(adb shell wm density | tail -n 1 | sed -E 's/.*: *([0-9]+).*/\1/')"
[[ "$W" =~ ^[0-9]+$ && "$H" =~ ^[0-9]+$ && "$DENSITY" =~ ^[0-9]+$ ]] || { echo "capture.sh: could not read 'adb shell wm size' / 'wm density'" >&2; exit 1; }
read -r TOP BOTTOM <<< "$(adb shell dumpsys window displays | python3 "$SRC/insets.py" --density "$DENSITY")"
TOP="${CROP_TOP:-$TOP}"; BOTTOM="${CROP_BOTTOM:-$BOTTOM}"
echo "display ${W}x${H} @ ${DENSITY} dpi; crop top=$TOP bottom=$BOTTOM px (CROP_TOP / CROP_BOTTOM override)"

t() { adb shell input tap "$1" "$2"; sleep "${3:-1.5}"; }
shot() { sleep 1; adb exec-out screencap -p > "$OUT/$1.png"; }
# swipe_up [end-y]: drag from 78% down the screen up to end-y (default: a third of the way down).
swipe_up() { adb shell input swipe $((W / 2)) $((H * 78 / 100)) $((W / 2)) "${1:-$((H / 3))}" 400; sleep 1; }

# Clean status bar (demo mode) and a fresh install state.
adb shell settings put global sysui_demo_allowed 1
for c in "enter" "clock -e hhmm 0900" "battery -e level 100 -e plugged false" \
         "network -e wifi show -e level 4 -e fully true" "notifications -e visible false"; do
  # shellcheck disable=SC2086  # $c must split into separate demo-mode arguments
  adb shell am broadcast -a com.android.systemui.demo -e command $c >/dev/null
done
adb shell pm clear $PKG >/dev/null
adb shell pm grant $PKG android.permission.POST_NOTIFICATIONS 2>/dev/null || true
adb shell am start -n $ACTIVITY >/dev/null; sleep 6

# ---- flow: one shot per card. Cold-launch between flows if back-presses drift. ----
shot home
# t 540 2272; shot tab2        # tap coordinates are device pixels, read off a screencap
# swipe_up; shot scrolled

adb shell am broadcast -a com.android.systemui.demo -e command exit >/dev/null
adb shell am force-stop $PKG
# Strip the status bar band (clock) and the navigation bar band (gesture pill).
for f in "$OUT"/*.png; do python3 "$SRC/crop.py" "$f" "$f" "$TOP" "$BOTTOM"; done
echo "captured into $OUT (cropped $TOP / $BOTTOM px)"
