#!/bin/sh
# The web check: builds examples/web-check.sur for the browser, then drives it in Chromium, Firefox and
# WebKit and compares the canvas with the same tree painted natively (see check.mjs).
#
#     SURAES=/path/to/suraes sh tools/web/check.sh [--browsers chromium,firefox,webkit]
#
# Needs Node (v20 or later). Playwright and pngjs are installed into tools/web/.rig, a test
# rig only: the app and the page use no Node and no npm package. Set PLAYWRIGHT_DIR to a folder
# that has them to skip the install.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
ui=$(cd "$here/../.." && pwd)
export SURAES=${SURAES:-suraes}
rig=${PLAYWRIGHT_DIR:-$here/.rig}
if [ ! -d "$rig/node_modules/playwright" ]; then
    mkdir -p "$rig"
    (cd "$rig" && npm init -y >/dev/null && npm install playwright pngjs && npx playwright install chromium firefox webkit)
fi
export PLAYWRIGHT_DIR=$rig
site=$ui/build/web-check
rm -rf "$site"
mkdir -p "$site/fonts"
(cd "$ui/examples" && "$SURAES" build web-check.sur --target wasm32-wasi -o "$site/app.wasm")
cp "$ui/web/index.html" "$ui/web/loader.js" "$site/"
cp "$ui/fonts/"*.ttf "$site/fonts/"
# the symbol fonts the scene's "☐ ✕" need are not shipped in ui/fonts yet: use the ones named by
# SYMBOL_FONTS (two files, Noto Sans Symbols and Symbols 2) when given
n=/usr/share/fonts/truetype/noto
files="\"/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf\": \"fonts/Roboto-Regular.ttf\", \"$n/NotoSansArabic-Regular.ttf\": \"fonts/NotoSansArabic-Regular.ttf\", \"$n/NotoSansDevanagari-Regular.ttf\": \"fonts/NotoSansDevanagari-Regular.ttf\""
if [ -n "${SYMBOL_FONTS:-}" ]; then
    set -- $SYMBOL_FONTS "$@"
    cp "$1" "$site/fonts/NotoSansSymbols-Regular.ttf"
    cp "$2" "$site/fonts/NotoSansSymbols2-Regular.ttf"
    shift 2
    files="$files, \"$n/NotoSansSymbols-Regular.ttf\": \"fonts/NotoSansSymbols-Regular.ttf\", \"$n/NotoSansSymbols2-Regular.ttf\": \"fonts/NotoSansSymbols2-Regular.ttf\""
fi
printf '{"files": {%s}}\n' "$files" > "$site/files.json"
# the public API's answers in a browser
api=$ui/build/web-api-check
rm -rf "$api"
mkdir -p "$api/assets"
(cd "$ui/examples" && "$SURAES" build web-api-check.sur --target wasm32-wasi -o "$api/app.wasm")
cp "$site/index.html" "$site/loader.js" "$site/files.json" "$api/"
cp -R "$site/fonts" "$api/fonts"
echo hello > "$api/assets/note.txt"
printf '%s' "$(sed 's/}}$/}, "lazy": {"\/assets\/note.txt": "assets\/note.txt"}}/' "$site/files.json")" > "$api/files.json"
exec node "$here/check.mjs" "$site" "$api" --out "$ui/build/web-check-out" "$@"
