#!/bin/sh
# The benchmarks on macOS: builds every client against ONE SQLite (Homebrew's, 3.55 by
# default) where the client can use a system library, runs them in turns, and prints the
# median of each workload. From bench/ (needs suraes, a C compiler, cargo, go, node, and
# python3 with its sqlite3 module):
#
#     sh run-macos.sh [rounds, 5]
#
# SQLITE_PREFIX is the SQLite to link (default: Homebrew's `sqlite`); the clients that carry
# their own SQLite (better-sqlite3, modernc.org/sqlite, rusqlite with `bundled`) say which in
# their first line.
set -eu
cd "$(dirname "$0")"
ROUNDS=${1:-5}
SQLITE_PREFIX=${SQLITE_PREFIX:-$(brew --prefix sqlite)}
OUT=${OUT:-/tmp/sqlite-bench-out}
mkdir -p "$OUT"
export SURAES_SQLITE_LIB=$SQLITE_PREFIX/lib/libsqlite3.dylib
export SQLITE3_LIB_DIR=$SQLITE_PREFIX/lib SQLITE3_INCLUDE_DIR=$SQLITE_PREFIX/include

# STEP=build only builds, STEP=run only runs what was built (the timed part, which is
# short): the default does both.
STEP=${STEP:-all}
if [ "$STEP" != run ]; then
echo "== building"
cc -O2 -I"$SQLITE_PREFIX/include" -o "$OUT/c" c/main.c -L"$SQLITE_PREFIX/lib" -lsqlite3 -Wl,-rpath,"$SQLITE_PREFIX/lib"
cc -O2 -o "$OUT/c_system" c/main.c -lsqlite3
(cd suraes && suraes build >/dev/null && cp build/sqlitebench "$OUT/suraes")
(cd rust && cargo build --release -q 2>&1 | tail -1 && cp target/release/sqlitebench "$OUT/rusqlite" &&
    CARGO_TARGET_DIR=target/bundled cargo build --release -q --features bundled 2>&1 | tail -1 &&
    cp target/bundled/release/sqlitebench "$OUT/rusqlite_bundled")
(cd go && CGO_CFLAGS="-I$SQLITE_PREFIX/include" CGO_LDFLAGS="-L$SQLITE_PREFIX/lib -Wl,-rpath,$SQLITE_PREFIX/lib" \
    go build -tags libsqlite3 -o "$OUT/go_mattn" . 2>/dev/null && go build -tags modernc -o "$OUT/go_modernc" .)
(cd node && npm install --no-audit --no-fund >/dev/null 2>&1)
fi
[ "$STEP" = build ] && exit 0

echo "== running $ROUNDS rounds"
python3 compare.py "$ROUNDS" "suraes=$OUT/suraes" "c=$OUT/c" "rusqlite=$OUT/rusqlite" "go-mattn=$OUT/go_mattn" \
    "python=python3 python/main.py" "node=node node/main.js" "rusqlite-bundled=$OUT/rusqlite_bundled" \
    "go-modernc=$OUT/go_modernc"
echo
echo "== suraes and C with the system's SQLite"
SURAES_SQLITE_LIB= python3 compare.py "$ROUNDS" "suraes-system=$OUT/suraes" "c-system=$OUT/c_system"
