#!/bin/bash
# Runs every check CI runs, locally: tests/run.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$HERE/.."
python3 -m unittest discover -s "$HERE" -v
bash -n "$ROOT"/skills/app-launch-kit/scripts/*.sh "$ROOT"/skills/app-launch-kit/assets/store-src/*.sh "$HERE"/*.sh
node --check "$ROOT/skills/app-launch-kit/scripts/record.mjs"
bash "$HERE/render-sh.test.sh"
node --test "$HERE/record-mjs-timeout.test.mjs"
