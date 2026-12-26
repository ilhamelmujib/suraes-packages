#!/bin/sh
# The web check: builds examples/web-check.sur for the browser, then drives it in Chromium, Firefox and
# WebKit and compares the canvas with the same tree painted natively (see check.mjs).
#
#     SURAES=/path/to/suraes sh tools/web/check.sh [--browsers chromium,firefox,webkit]
#
# The network scenes need a compiler with the browser-http std (WEB_NET=0 skips them).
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
    (cd "$rig" && npm init -y >/dev/null && npm install playwright pngjs axe-core && npx playwright install chromium firefox webkit)
fi
export PLAYWRIGHT_DIR=$rig
# a loader that does not parse opens no page at all: say so before the builds, not as a timeout after them
node --check "$ui/web/loader.js"
node --check "$ui/web/media.js"
# one folder with a site for each scene: the app's wasm, the page, its fonts and files.json, whose
# "app" is the id that keeps the storage of two apps on one origin apart
sites=$ui/build/web-sites
rm -rf "$sites"
mkdir -p "$sites"
n=/usr/share/fonts/truetype/noto
files="\"/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf\": \"fonts/Roboto-Regular.ttf\", \"$n/NotoSansArabic-Regular.ttf\": \"fonts/NotoSansArabic-Regular.ttf\", \"$n/NotoSansDevanagari-Regular.ttf\": \"fonts/NotoSansDevanagari-Regular.ttf\""
# the symbol fonts the scene's "☐ ✕" need are not shipped in ui/fonts yet: use the ones named by
# SYMBOL_FONTS (two files, Noto Sans Symbols and Symbols 2) when given
symbols=""
if [ -n "${SYMBOL_FONTS:-}" ]; then
    set -- $SYMBOL_FONTS "$@"
    symbols="$1 $2"
    shift 2
    files="$files, \"$n/NotoSansSymbols-Regular.ttf\": \"fonts/NotoSansSymbols-Regular.ttf\", \"$n/NotoSansSymbols2-Regular.ttf\": \"fonts/NotoSansSymbols2-Regular.ttf\""
fi
# site NAME EXAMPLE [EXTRA JSON]: builds examples/EXAMPLE.sur into $sites/NAME
site() {
    name=$1; example=$2; extra=${3:-}
    d=$sites/$name
    mkdir -p "$d/fonts"
    (cd "$ui/examples" && "$SURAES" build "$example.sur" --target wasm32-wasi -o "$d/app.wasm") || exit 1
    cp "$ui/web/index.html" "$ui/web/loader.js" "$ui/web/media.js" "$d/"
    cp "$ui/fonts/"*.ttf "$d/fonts/"
    if [ -n "$symbols" ]; then
        set -- $symbols
        cp "$1" "$d/fonts/NotoSansSymbols-Regular.ttf"
        cp "$2" "$d/fonts/NotoSansSymbols2-Regular.ttf"
    fi
    printf '{"app": "%s", "files": {%s}%s}\n' "$name" "$files" "$extra" > "$d/files.json"
}
only=""
case " $* " in *" --only a11y "*) only=a11y ;; esac
# the accessibility scenes: a form with every kind of widget, then the two galleries (their pictures are not
# there: a picture without a label is left out of the tree)
site a11y web-a11y-check
site gallery gallery
site components components-gallery
site ids web-ids-check
site code web-code-check
if [ "$only" != a11y ]; then
site check web-check
site api web-api-check ', "lazy": {"/assets/note.txt": "assets/note.txt"}'
mkdir -p "$sites/api/assets"
echo hello > "$sites/api/assets/note.txt"
site storage web-storage-check
# the device services: a page, and the sign-in callback page (a copy of the loader's page: it tells the app's window and closes)
site services web-services-check
mkdir -p "$sites/services/callback" && cp "$ui/web/index.html" "$ui/web/loader.js" "$sites/services/callback/"

# media: sound, video, recording and the camera (the test clip and tone are in tools/web/media, made with ffmpeg:
# a 3 s VP8 + Opus clip of 128x72 and a 3 s 440 Hz tone at 8 kHz; the tone is a file of the app, the clip an asset)
site media web-media-check ', "lazy": {"/assets/clip.webm": "assets/clip.webm"}'
mkdir -p "$sites/media/assets"
cp "$here/media/clip.webm" "$here/media/tone.wav" "$sites/media/assets/"
sed 's|"files": {|"files": {"/home/tone.wav": "assets/tone.wav", |' "$sites/media/files.json" > "$sites/media/files.tmp" && mv "$sites/media/files.tmp" "$sites/media/files.json"
# a second app of the same program on the same origin, with its own id
mkdir -p "$sites/storage2" && cp -R "$sites/storage/." "$sites/storage2/" && sed 's/"storage"/"storage2"/' "$sites/storage/files.json" > "$sites/storage2/files.json"
# SQLite in the page: the sqlite package (next to ui in suraes-packages) with its SQLite linked into the program
if [ -d "$ui/../sqlite/wasm" ]; then
    mkdir -p "$sites/sqlite"
    cp -R "$sites/storage/." "$sites/sqlite/"
    (cd "$here/sqlite-app" && SURAES_ALLOW_NEWER=1 "$SURAES" build --target wasm32-wasi -o "$sites/sqlite/app.wasm") || exit 1
    sed 's/"storage"/"sqlite"/' "$sites/storage/files.json" > "$sites/sqlite/files.json"
fi
# the network scenes need a compiler whose std reaches the browser's fetch (WEB_NET=0 leaves them out)
if [ "${WEB_NET:-1}" != 0 ]; then
    site net web-net-check
    # a real package against the fake endpoint: the openai client reading a chat stream (the package is
    # pinned to an older suraes, hence SURAES_ALLOW_NEWER)
    # the websocket package against a server written by hand in the rig (wsserver.mjs)
    if [ -d "$ui/../websocket" ]; then
        mkdir -p "$sites/ws"
        cp -R "$sites/net/." "$sites/ws/"
        (cd "$here/ws-app" && SURAES_ALLOW_NEWER=1 "$SURAES" build --target wasm32-wasi -o "$sites/ws/app.wasm") || exit 1
        sed 's/"net"/"ws"/' "$sites/net/files.json" > "$sites/ws/files.json"
    fi
    if [ -d "$ui/../openai" ]; then
        cp -R "$sites/net/." "$sites/ai/" 2>/dev/null || { mkdir -p "$sites/ai" && cp -R "$sites/net/." "$sites/ai/"; }
        (cd "$here/ai-app" && SURAES_ALLOW_NEWER=1 "$SURAES" build --target wasm32-wasi -o "$sites/ai/app.wasm") || exit 1
        sed 's/"net"/"ai"/' "$sites/net/files.json" > "$sites/ai/files.json"
    fi
fi
fi
# with arguments: one run as asked. Without: the three browsers side by side, each with ports, sites and
# pictures of its own; what they said is printed browser by browser
[ $# -eq 0 ] || exec node "$here/check.mjs" "$sites" --out "$ui/build/web-check-out" "$@"
n=0
for b in chromium firefox webkit; do
    n=$((n + 100))
    (r=0; node "$here/check.mjs" "$sites" --browsers $b --ports $n --out "$ui/build/web-check-out-$b" > "$sites/$b.log" 2>&1 || r=$?; echo $r > "$sites/$b.exit") &
done
wait
r=0
for b in chromium firefox webkit; do
    cat "$sites/$b.log"
    [ "$(cat "$sites/$b.exit")" = 0 ] || { echo "$b: failed"; r=1; }
done
exit $r
