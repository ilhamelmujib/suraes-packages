#!/bin/sh
# Builds and runs every client against the sink (bench/sink), each workload in a process of
# its own.
#
#     sh run.sh
#
# Takes the lock (BENCH_LOCK, a folder made with mkdir) while it runs, so that two
# benchmarks on one machine never overlap. Output: results.txt, one line per client,
# workload and run: `client workload ms cpu_ms rss_kb wall_ms`; see README.md. CLIENTS="suraes"
# runs only those clients, and KEEP=1 adds to the file instead of starting it again.
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
export SINK=${SINK:-127.0.0.1:12525}
LOCK=${BENCH_LOCK:-${TMPDIR:-/tmp}/smtpbench.lock}
OUT=${OUT:-results.txt}
RUNS=${RUNS:-3}
export ROUNDS=${ROUNDS:-3}
BIN=${BIN:-build}
mkdir -p "$BIN"

while ! mkdir "$LOCK" 2>/dev/null; do
    echo "waiting for $LOCK"
    sleep 15
done
SINK_PID=
cleanup() {
    [ -n "$SINK_PID" ] && kill "$SINK_PID" 2>/dev/null
    rmdir "$LOCK"
}
trap cleanup EXIT INT TERM

if [ -z "${SKIP_BUILD:-}" ]; then
    (cd suraes && "$SURAES" build)
    (cd go && go build -o "../$BIN/smtpbench-go" .)
    (cd rust && cargo build --release)
    (cd sink && go build -o "../$BIN/sink" .)
    (cd node && npm install --silent)
fi

"$BIN/sink" -addr "$SINK" 2>/dev/null &
SINK_PID=$!
sleep 1

[ -n "${KEEP:-}" ] || : > "$OUT"
ALL="startup seq_small_5000 seq_rich_2000 pool_small_c16_20000 large_10mb build_small_100k build_rich_20k"
for client in ${CLIENTS:-suraes gomail netsmtp lettre-sync lettre-tokio nodemailer smtplib}; do
    case $client in
        suraes) cmd="suraes/build/smtpbench" ;;
        gomail) cmd="$BIN/smtpbench-go gomail" ;;
        netsmtp) cmd="$BIN/smtpbench-go netsmtp" ;;
        lettre-sync) cmd="rust/target/release/smtpbench sync" ;;
        lettre-tokio) cmd="rust/target/release/smtpbench tokio" ;;
        nodemailer) cmd="node node/bench.js" ;;
        smtplib) cmd="python3 python/bench.py" ;;
    esac
    for w in $ALL; do
        r=1
        while [ $r -le "$RUNS" ]; do
            if [ "$w" = startup ]; then
                # 20 processes in a row: one is too short for time(1) (10 ms steps); the loop's own
                # cost (sh starting `true`) is taken off
                : > run.out
                /usr/bin/time -l sh -c "i=0; while [ \$i -lt 20 ]; do ONLY=startup $cmd >> run.out; i=\$((i+1)); done" 2> run.err || true
                /usr/bin/time -l sh -c "i=0; while [ \$i -lt 20 ]; do ONLY=startup true; i=\$((i+1)); done" 2> base.err || true
                ms=$(awk '$1=="startup" {print $2}' run.out | sort -n | awk '{a[NR]=$1} END {print a[int((NR+1)/2)]}')
                cpu=$(awk '/ real / && / user / {print ($3 + $5) * 1000}' run.err | head -1)
                bcpu=$(awk '/ real / && / user / {print ($3 + $5) * 1000}' base.err | head -1)
                wall=$(awk '/ real / && / user / {print $1 * 1000}' run.err | head -1)
                bwall=$(awk '/ real / && / user / {print $1 * 1000}' base.err | head -1)
                rss=$(awk '/maximum resident set size/ {print int($1/1024)}' run.err | head -1)
                echo "$client $w ${ms:-0} $(awk -v a="${cpu:-0}" -v b="${bcpu:-0}" 'BEGIN {printf "%d", (a - b) / 20}') ${rss:-0} $(awk -v a="${wall:-0}" -v b="${bwall:-0}" 'BEGIN {printf "%.1f", (a - b) / 20}')" >> "$OUT"
            else
                # the program's own time of the workload (best of ROUNDS inside) and the
                # process's CPU time and peak memory, from time(1)
                /usr/bin/time -l env ONLY=$w $cmd > run.out 2> run.err || true
                ms=$(awk -v w="$w" '$1==w {print $2}' run.out | head -1)
                cpu=$(awk '/ real / && / user / {print int(($3 + $5) * 1000)}' run.err | head -1)
                rss=$(awk '/maximum resident set size/ {print int($1/1024)}' run.err | head -1)
                wall=$(awk '/ real / && / user / {print int($1 * 1000)}' run.err | head -1)
                echo "$client $w ${ms:-0} ${cpu:-0} ${rss:-0} ${wall:-0}" >> "$OUT"
            fi
            r=$((r + 1))
        done
    done
done
rm -f run.out run.err base.err
echo "wrote $OUT"
