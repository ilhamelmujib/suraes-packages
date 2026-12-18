#!/bin/sh
# Builds tests/fixture/server.sur and prints the path of the program.
#     sh tests/fixture/build.sh
set -eu
PKG=$(cd "$(dirname "$0")/../.." && pwd)
OUT="$PKG/build/fixture"
SURAES=${SURAES:-suraes}
mkdir -p "$OUT"
if [ ! -d "$OUT/proj" ]; then
    (cd "$OUT" && "$SURAES" new proj >/dev/null)
    rm -f "$OUT/proj/src/greet.sur" "$OUT/proj/tests/greet_test.sur"
fi
cp "$PKG/tests/fixture/server.sur" "$OUT/proj/src/main.sur"
rm -rf "${OUT:?}/proj/build"
grep -q "^mcp = " "$OUT/proj/suraes.toml" || (cd "$OUT/proj" && "$SURAES" add mcp --path "$PKG" >/dev/null)
(cd "$OUT/proj" && "$SURAES" build >/dev/null)
echo "$OUT/proj/build/proj"
