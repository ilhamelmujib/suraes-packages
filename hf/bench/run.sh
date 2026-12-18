#!/bin/sh
# Runs run.py while holding the benchmark lock (other benchmarks of the machine take it too).
LOCK=${HFBENCH_LOCK:-/tmp/bench.lock}
while ! mkdir "$LOCK" 2>/dev/null; do
    echo "waiting for $LOCK" >&2
    sleep 20
done
trap 'rmdir "$LOCK"' EXIT INT TERM
python3 "$(dirname "$0")/run.py" "$@"
