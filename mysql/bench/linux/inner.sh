#!/bin/sh
# Runs inside the surmy-bench container (see run.sh): builds every client and runs the
# benchmarks against the server in the container named by MYSQL_HOST.
set -eu
cd /bench
OUT=/out
mkdir -p $OUT
# the suraes program was compiled on the host (an object file and the runtime)
gcc /lnx/prog.o /lnx/rt.o -o $OUT/suraes_main -lm -lpthread -ldl
gcc /lnx/pool.o /lnx/rt.o -o $OUT/suraes_pool -lm -lpthread -ldl
gcc -O2 -o $OUT/c_main c/main.c $(mariadb_config --cflags --libs 2>/dev/null || echo "-I/usr/include/mariadb -lmariadb")
retry() { for i in 1 2 3 4 5 6; do "$@" && return 0; sleep 3; done; return 1; }
(cd go && retry env CGO_ENABLED=0 go build -o $OUT/go_main .)
(cd go-pool && retry env CGO_ENABLED=0 go build -o $OUT/go_pool .)
(cd rust && CARGO_TARGET_DIR=$OUT/rust cargo build --release 2>&1 | tail -1)
(cd node && npm install --no-audit --no-fund >/dev/null 2>&1)
export MYSQL_HOST MYSQL_PORT MYSQL_USER MYSQL_DB
export MYSQL_URL="mysql://$MYSQL_USER@$MYSQL_HOST:$MYSQL_PORT/$MYSQL_DB?ssl-mode=disabled"
ROUNDS=${ROUNDS:-3}
echo "# single connection"
python3 compare.py "$ROUNDS" "suraes=$OUT/suraes_main" "c=$OUT/c_main" "rust=$OUT/rust/release/mybench" \
  "go=$OUT/go_main" "node=node node/main.js" "python=python3 python/main.py" -- ${WORKLOADS:-point rows rows-all rows-named insert batch load}
echo "# pool"
python3 compare.py "$ROUNDS" "suraes=$OUT/suraes_pool" "rust=$OUT/rust/release/pool" "go=$OUT/go_pool" \
  "node=node node/pool.js" "python=python3 python/pool.py"
