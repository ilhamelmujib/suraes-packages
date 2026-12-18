#!/bin/sh
# Builds and runs every client against the server in MONGO_URL (default: a local one).
#
#     MONGO_URL='mongodb://root:pw@127.0.0.1:27017/?authSource=admin' sh run.sh
#
# Each timed run takes a lock (BENCH_LOCK, a folder made with mkdir) so that two
# benchmarks on one machine never overlap. Output: results.txt, one line per
# client and workload; see README.md.
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
export MONGO_URL=${MONGO_URL:-mongodb://127.0.0.1:27017}
# the same server without the login (for the startup without SCRAM)
export MONGO_URL_NOAUTH=${MONGO_URL_NOAUTH:-$MONGO_URL}
LOCK=${BENCH_LOCK:-${TMPDIR:-/tmp}/mongobench.lock}
OUT=${OUT:-results.txt}
ROUNDS=${ROUNDS:-3}

if [ -z "${SKIP_BUILD:-}" ]; then
    (cd suraes && "$SURAES" build)
    (cd go && go build -o mongobench-go .)
    (cd rust && cargo build --release)
fi

while ! mkdir "$LOCK" 2>/dev/null; do
    echo "waiting for $LOCK"
    sleep 5
done
trap 'rmdir "$LOCK"' EXIT INT TERM

: > "$OUT"
WORKLOADS="startup startup_noauth bson_encode_100k bson_decode_100k bson_decode_struct_100k insert_one_c1_2000 insert_one_c32_6400 insert_many_10k find_one_by_id_c1_3000 find_10k_struct find_10k_flat find_10k_doc"
for client in suraes go rust; do
    case $client in
        suraes) exe=suraes/build/mongobench ;;
        go) exe=go/mongobench-go ;;
        rust) exe=rust/target/release/mongobench ;;
    esac
    for w in seed $WORKLOADS; do
        r=1
        while [ $r -le "$ROUNDS" ]; do
            # the program's own time of the workload (best of 5 inside) and the
            # process's CPU time and peak memory, from time(1)
            /usr/bin/time -l env ONLY=$w "$exe" > run.out 2> run.err || true
            ms=$(awk -v w="$w" '$1==w {print $2}' run.out | head -1)
            cpu=$(awk '/ real / && / user / {print int(($3 + $5) * 1000)}' run.err | head -1)
            rss=$(awk '/maximum resident set size/ {print int($1/1024)}' run.err | head -1)
            wall=$(awk '/ real / && / user / {print int($1 * 1000)}' run.err | head -1)
            echo "$client $w ${ms:-0} ${cpu:-0} ${rss:-0} ${wall:-0}" >> "$OUT"
            r=$((r + 1))
        done
    done
done
rm -f run.out run.err
echo "wrote $OUT"
