#!/bin/sh
# Builds sqlite3.o: SQLite's amalgamation and vfs.c and libc.c as ONE relocatable WebAssembly object
# (wasm32, no libc linked in: malloc, memcpy, open, read... come from the suraes runtime when a program
# is built with `suraes build --target wasm32-wasi --link sqlite3.o`, see the README, "In a browser").
#
#   sh build.sh [WASI_SDK_DIR]      -> sqlite3.o next to this script
#
# Needs wasi-sdk (clang and wasm-ld; wasi-sdk 35 was used) and the SQLite amalgamation, which is
# downloaded here if it is not in ./src (version and checksum are pinned below).
set -eu
cd "$(dirname "$0")"
SDK=${1:-${WASI_SDK_PATH:-/opt/wasi-sdk}}
VER=3550000
YEAR=2026
SHA256=c3408626159420e3096ff78825648787eb92e3e1250ecbae1ea096cfeb1fd782
if [ ! -f src/sqlite3.c ]; then
    mkdir -p src
    curl -sSL -o src/a.zip "https://www.sqlite.org/$YEAR/sqlite-amalgamation-$VER.zip"
    echo "$SHA256  src/a.zip" | shasum -a 256 -c -
    unzip -qoj src/a.zip "sqlite-amalgamation-$VER/sqlite3.c" "sqlite-amalgamation-$VER/sqlite3.h" -d src
    rm src/a.zip
fi
CC="$SDK/bin/clang --target=wasm32-wasip1 --sysroot=$SDK/share/wasi-sysroot -Oz -mcpu=mvp -mbulk-memory -fno-builtin -fno-stack-protector"
D="-DSQLITE_OS_OTHER=1 -DSQLITE_THREADSAFE=0 -DSQLITE_OMIT_LOAD_EXTENSION -DSQLITE_OMIT_WAL
   -DSQLITE_TEMP_STORE=3 -DSQLITE_OMIT_SHARED_CACHE -DSQLITE_OMIT_DEPRECATED -DSQLITE_OMIT_LOCALTIME
   -DSQLITE_DEFAULT_MEMSTATUS=0 -DSQLITE_DQS=0"
T=$(mktemp -d)
$CC -c $D -Isrc -o "$T/sqlite3.o" src/sqlite3.c
$CC -c -Isrc -o "$T/vfs.o" vfs.c
$CC -c -o "$T/libc.o" libc.c
"$SDK/bin/wasm-ld" -r -o sqlite3.o "$T/sqlite3.o" "$T/vfs.o" "$T/libc.o"
rm -rf "$T"
ls -l sqlite3.o
