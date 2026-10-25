#!/bin/bash
# Regression test for render.sh's missing-capture handling (issue #5): a missing capture or
# icon fails the run and is listed; --allow-missing turns that into a skip. Chrome is stubbed
# by a script that only creates the --screenshot file, so this runs on any machine.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RENDER="$HERE/../skills/app-launch-kit/assets/store-src/render.sh"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
cat > "$TMP/chrome" <<'STUB'
#!/bin/bash
for a in "$@"; do case "$a" in --screenshot=*) : > "${a#--screenshot=}";; esac; done
STUB
chmod +x "$TMP/chrome"
export CHROME="$TMP/chrome"
mkdir -p "$TMP/raw"
pass=0; fail=0
check() { if eval "$2"; then pass=$((pass + 1)); echo "ok   $1"; else fail=$((fail + 1)); echo "FAIL $1"; fi; }
run() { set +e; "$RENDER" "$@" >"$TMP/out.log" 2>"$TMP/err.log"; rc=$?; set -e; }

# 1. No captures, no icon: exit 1, every absent asset listed, everything else still rendered.
run "$TMP/raw" "$TMP/out1"
check "exit 1 when captures are missing" '[ "$rc" -eq 1 ]'
for a in phone-1-home.png phone-2-x.png tablet7-1-home.png app_icon-512.png; do
  check "stderr names $a" 'grep -q "MISSING $a" "$TMP/err.log"'
done
check "summary counts 4 assets" 'grep -q "4 asset(s) not rendered" "$TMP/err.log"'
for a in phone-8-claim.png feature-graphic.png endcard.png; do
  check "$a still rendered" '[ -f "$TMP/out1/$a" ]'
done
check "no success line on failure" '! grep -q "rendered into" "$TMP/out.log"'

# 2. --allow-missing: exit 0, skips on stdout, stderr clean.
run --allow-missing "$TMP/raw" "$TMP/out2"
check "--allow-missing exits 0" '[ "$rc" -eq 0 ]'
check "--allow-missing reports skips" 'grep -q "skip phone-1-home.png" "$TMP/out.log"'
check "--allow-missing keeps stderr clean" '[ ! -s "$TMP/err.log" ]'
check "--allow-missing prints the success line" 'grep -q "rendered into" "$TMP/out.log"'

# 3. Captures present, icon absent: only the icon is reported, every card renders.
: > "$TMP/raw/home.png"; : > "$TMP/raw/x.png"
run "$TMP/raw" "$TMP/out3"
check "exit 1 when only the icon is missing" '[ "$rc" -eq 1 ]'
check "only the icon is listed" '[ "$(grep -c MISSING "$TMP/err.log")" -eq 1 ] && grep -q "MISSING app_icon-512.png" "$TMP/err.log"'
for a in phone-1-home.png phone-2-x.png tablet7-1-home.png tablet10-1-home.png; do
  check "$a rendered" '[ -f "$TMP/out3/$a" ]'
done

echo "render-sh: $pass passed, $fail failed"
[ "$fail" -eq 0 ]
