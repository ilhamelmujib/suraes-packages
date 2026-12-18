#!/bin/sh
# Tests the package on Linux, in Docker (containers named sursq-*):
#
#   1. suraes is built inside a container from the suraes repository (mounted read-only
#      and copied), once (it is kept in the volume sursq-suraes);
#   2. `suraes test` runs in a container that has libsqlite3-0 but not libsqlite3-dev:
#      there is no sqlite3.h, and the package does not need one;
#   3. a program that opens a database runs in a container with no libsqlite3 at all, to
#      show the message.
#
#     sh bench/linux/run.sh /path/to/suraes
#
set -eu
SURAES_SRC=${1:?usage: run.sh /path/to/suraes}
PKG=$(cd "$(dirname "$0")/../.." && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
docker image inspect sursq-linux >/dev/null 2>&1 || docker build -t sursq-linux "$HERE"
docker volume create sursq-suraes >/dev/null
if ! docker run --rm -v sursq-suraes:/work sursq-linux test -x /work/suraes/build/suraes; then
    docker run --rm --name sursq-build -v "$SURAES_SRC":/src:ro -v sursq-suraes:/work sursq-linux \
        sh -c 'rm -rf /work/suraes && cp -r /src /work/suraes && cd /work/suraes && sh bootstrap/build.sh'
fi
echo "== tests, with libsqlite3-0 and no libsqlite3-dev"
docker run --rm --name sursq-test -v "$PKG":/pkg:ro -v sursq-suraes:/work sursq-linux sh -c '
    test ! -e /usr/include/sqlite3.h && echo "(no sqlite3.h here)"
    rm -rf /tmp/sqlite && cp -r /pkg /tmp/sqlite && rm -rf /tmp/sqlite/build /tmp/sqlite/bench
    cd /tmp/sqlite && /work/suraes/build/suraes test'
echo "== a program, built here, run where libsqlite3 is not installed"
docker run --rm --name sursq-build2 -v "$PKG":/pkg:ro -v sursq-suraes:/work sursq-linux sh -c '
    rm -rf /tmp/nl && mkdir /tmp/nl && cp -r /pkg/bench/linux/nolib/. /tmp/nl && cd /tmp/nl &&
    /work/suraes/build/suraes build >/dev/null && cp build/nolib /work/nolib-bin'
docker run --rm --name sursq-nolib -v sursq-suraes:/work:ro debian:bookworm-slim sh -c '
    ls /usr/lib/*/libsqlite3* 2>/dev/null || echo "(no libsqlite3 here)"; /work/nolib-bin'
