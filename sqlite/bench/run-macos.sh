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
# the SQLite that `rusqlite-bundled` carries (the amalgamation of the libsqlite3-sys crate it
# builds, with the crate's own flags and -O3, as its build script does) made into a library, so
# that suraes and C can be measured against the very same code
SRC=$(ls -d "${CARGO_HOME:-$HOME/.cargo}"/registry/src/*/libsqlite3-sys-*/sqlite3 2>/dev/null | tail -1)
if [ -n "$SRC" ]; then
    cc -O3 -shared -fPIC -o "$OUT/libsqlite3-bundled.dylib" "$SRC/sqlite3.c" -I"$SRC" \
        -DSQLITE_CORE -DSQLITE_DEFAULT_FOREIGN_KEYS=1 -DSQLITE_ENABLE_API_ARMOR -DSQLITE_ENABLE_COLUMN_METADATA \
        -DSQLITE_ENABLE_DBSTAT_VTAB -DSQLITE_ENABLE_FTS3 -DSQLITE_ENABLE_FTS3_PARENTHESIS -DSQLITE_ENABLE_FTS5 \
        -DSQLITE_ENABLE_JSON1 -DSQLITE_ENABLE_LOAD_EXTENSION=1 -DSQLITE_ENABLE_MEMORY_MANAGEMENT -DSQLITE_ENABLE_RTREE \
        -DSQLITE_ENABLE_STAT4 -DSQLITE_SOUNDEX -DSQLITE_THREADSAFE=1 -DSQLITE_USE_URI -DHAVE_USLEEP=1 -DHAVE_ISNAN \
        -install_name "$OUT/libsqlite3-bundled.dylib" 2>/dev/null
    cc -O2 -I"$SRC" -o "$OUT/c_bundled" c/main.c -L"$OUT" -lsqlite3-bundled
fi
# the same for better-sqlite3's SQLite: its amalgamation with the defines of its build
# (deps/defines.gypi), as a library for suraes and C
NODESQL=node/node_modules/better-sqlite3/deps
if [ -f "$NODESQL/sqlite3/sqlite3.c" ]; then
    DEFS=$(python3 -c "import ast,sys;print(' '.join('-D'+d for d in ast.literal_eval(open(sys.argv[1]).read())['defines']))" "$NODESQL/defines.gypi")
    # shellcheck disable=SC2086
    cc -O3 -shared -fPIC -o "$OUT/libsqlite3-node.dylib" "$NODESQL/sqlite3/sqlite3.c" -I"$NODESQL/sqlite3" $DEFS \
        -install_name "$OUT/libsqlite3-node.dylib" 2>/dev/null
    cc -O2 -I"$NODESQL/sqlite3" -o "$OUT/c_nodelib" c/main.c -L"$OUT" -lsqlite3-node
fi
fi
[ "$STEP" = build ] && exit 0

echo "== running $ROUNDS rounds"
python3 compare.py "$ROUNDS" "suraes=$OUT/suraes" "c=$OUT/c" "rusqlite=$OUT/rusqlite" "go-mattn=$OUT/go_mattn" \
    "python=python3 python/main.py" "node=node node/main.js" "rusqlite-bundled=$OUT/rusqlite_bundled" \
    "go-modernc=$OUT/go_modernc"
echo
echo "== suraes and C with the system's SQLite"
SURAES_SQLITE_LIB= python3 compare.py "$ROUNDS" "suraes-system=$OUT/suraes" "c-system=$OUT/c_system"
if [ -f "$OUT/libsqlite3-bundled.dylib" ]; then
    echo
    echo "== suraes, C and rusqlite with the SQLite that rusqlite-bundled carries (3.50.2, the same library)"
    SURAES_SQLITE_LIB=$OUT/libsqlite3-bundled.dylib python3 compare.py "$ROUNDS" "suraes-bundled-lib=$OUT/suraes" \
        "c-bundled-lib=$OUT/c_bundled" "rusqlite-bundled=$OUT/rusqlite_bundled"
fi
if [ -f "$OUT/libsqlite3-node.dylib" ]; then
    echo
    echo "== suraes and C with the SQLite that better-sqlite3 carries (built with its defines), against node"
    SURAES_SQLITE_LIB=$OUT/libsqlite3-node.dylib python3 compare.py "$ROUNDS" "suraes-node-lib=$OUT/suraes" \
        "c-node-lib=$OUT/c_nodelib" "node=node node/main.js"
fi
