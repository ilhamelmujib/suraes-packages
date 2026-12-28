#!/bin/sh
# render.sh [samples] [file]: draws icon.html and keeps it as ../icon.png. CHROME is a Chrome or Chromium that runs without a window.
set -e
cd "$(dirname "$0")"
out="${2:-../icon.png}"
"${CHROME:?the path of a Chrome or Chromium}" --headless --use-angle=metal --enable-gpu --ignore-gpu-blocklist \
  --timeout=600000 --dump-dom "file://$PWD/icon.html?spp=${1:-1600}" | sed -n 's/.*base64,\([^"]*\)".*/\1/p' | base64 -d > "$out"
test -s "$out"
