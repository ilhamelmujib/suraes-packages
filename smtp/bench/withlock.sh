#!/bin/sh
# Runs a command while holding the benchmark lock: sh withlock.sh command args…
LOCK=${BENCH_LOCK:-${TMPDIR:-/tmp}/smtpbench.lock}
while ! mkdir "$LOCK" 2>/dev/null; do sleep 15; done
trap 'rmdir "$LOCK"' EXIT INT TERM
"$@"
