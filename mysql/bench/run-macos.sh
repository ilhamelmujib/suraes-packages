#!/bin/sh
# The benchmarks on macOS, against a MySQL server you started (see README.md). From bench/:
#
#     MYSQL_HOST=127.0.0.1 MYSQL_PORT=3306 MYSQL_USER=bench MYSQL_DB=bench \
#     PYTHON=/path/to/python-with-mysqlclient MYSQL_INCLUDE=... MYSQL_LIB=... sh run-macos.sh [rounds, 3]
#
# Builds every client into $OUT (default /tmp/mybench), then takes turns running them.
set -eu
cd "$(dirname "$0")"
ROUNDS=${1:-3}
OUT=${OUT:-/tmp/mybench}
PYTHON=${PYTHON:-python3}
MYSQL_PREFIX=${MYSQL_PREFIX:-$(brew --prefix mysql 2>/dev/null || echo /opt/homebrew/opt/mysql)}
MYSQL_INCLUDE=${MYSQL_INCLUDE:-$MYSQL_PREFIX/include/mysql}
MYSQL_LIB=${MYSQL_LIB:-$MYSQL_PREFIX/lib}
mkdir -p "$OUT"
cc -O2 -o "$OUT/c_main" c/main.c -I"$MYSQL_INCLUDE" -L"$MYSQL_LIB" -lmysqlclient -Wl,-rpath,"$MYSQL_LIB"
(cd go && go build -o "$OUT/go_main" .)
(cd go-pool && go build -o "$OUT/go_pool" .)
(cd rust && CARGO_TARGET_DIR="$OUT/rust" cargo build --release 2>&1 | tail -1)
(cd node && npm install --no-audit --no-fund >/dev/null 2>&1)
(cd suraes && suraes build -o "$OUT/suraes_main")
(cd suraes-pool && suraes build -o "$OUT/suraes_pool")
export MYSQL_HOST MYSQL_PORT MYSQL_USER MYSQL_DB
export MYSQL_URL="mysql://$MYSQL_USER@$MYSQL_HOST:$MYSQL_PORT/$MYSQL_DB?ssl-mode=disabled"
echo "# single connection"
python3 compare.py "$ROUNDS" "suraes=$OUT/suraes_main" "c=$OUT/c_main" "rust=$OUT/rust/release/mybench" \
  "go=$OUT/go_main" "node=node node/main.js" "python=$PYTHON python/main.py" -- ${WORKLOADS:-point rows rows-all rows-named insert batch load}
echo "# pool"
python3 compare.py "$ROUNDS" "suraes=$OUT/suraes_pool" "rust=$OUT/rust/release/pool" "go=$OUT/go_pool" \
  "node=node node/pool.js" "python=$PYTHON python/pool.py"
