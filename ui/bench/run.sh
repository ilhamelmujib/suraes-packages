#!/bin/sh
# Builds the benchmark and runs every workload, one process for each, ROUNDS times (3), and
# prints the median. Takes a lock (BENCH_LOCK, a folder made with mkdir) so that two
# benchmarks on one machine never overlap.
#
#     sh run.sh        (OUT says where the lines go: workload, best ms, check)
set -eu
cd "$(dirname "$0")"
ROOT=$(cd .. && pwd)
SURAES=${SURAES:-suraes}
LOCK=${BENCH_LOCK:-${TMPDIR:-/tmp}/uibench.lock}
OUT=${OUT:-results.txt}
ROUNDS=${ROUNDS:-3}
export FONT=${FONT:-$ROOT/fonts/Roboto-Regular.ttf}

(cd suraes && "$SURAES" build)
(cd frames && "$SURAES" build)

WORKLOADS="ascii_cold_17 ascii_warm_17 fill_screen fill_screen_alpha roundrect_12_cards roundrect_stroke_12 text_40_cold_51 text_40_warm_51 text_40_cold_17 text_40_warm_17 measure_40_17 scroll_copy blit_full blit_full_blend"

while ! mkdir "$LOCK" 2>/dev/null; do
    echo "waiting for $LOCK"
    sleep 5
done
trap 'rmdir "$LOCK"' EXIT INT TERM

: > "$OUT"
for w in $WORKLOADS; do
    r=1
    while [ $r -le "$ROUNDS" ]; do
        ONLY=$w suraes/build/uibench >> "$OUT"
        r=$((r + 1))
    done
done
r=1
while [ $r -le "$ROUNDS" ]; do
    SURAES_FRAMES=${FRAMES:-600} frames/build/uiframes >> "$OUT"
    r=$((r + 1))
done
python3 -I - "$OUT" <<'PY'
import sys, collections
rows = collections.OrderedDict()
for line in open(sys.argv[1]):
    p = line.split()
    if len(p) >= 2:
        rows.setdefault(p[0], []).append(float(p[1]))
for name, v in rows.items():
    v.sort()
    print("%-22s %10.3f ms" % (name, v[len(v) // 2]))
PY
