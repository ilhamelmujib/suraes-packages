#!/bin/sh
# Runs the tests of the package in the current folder in four parts at once (`PARTS`), and the
# ones that measure time (perf_test.sur) alone afterwards. Prints a line for each part, and
# everything a failed part said.
set -eu
SURAES=${SURAES:-suraes}
PARTS=${PARTS:-4}
logs=$(mktemp -d)
trap 'rm -rf "$logs"' EXIT

part() { # name, files…
    name=$1
    shift
    [ $# -gt 0 ] || return 0
    "$SURAES" test "$@" > "$logs/$name" 2>&1 || touch "$logs/$name.failed"
}

g=0
while [ "$g" -lt "$PARTS" ]; do
    # shellcheck disable=SC2046
    part "$g" $(ls tests/*_test.sur | grep -v /perf_test | awk -v g="$g" -v n="$PARTS" 'NR % n == g') &
    g=$((g + 1))
done
wait
[ ! -f tests/perf_test.sur ] || part perf tests/perf_test.sur

r=0
for f in "$logs"/*; do
    case $f in
        *.failed) r=1; cat "${f%.failed}" ;;
        *) echo "part $(basename "$f"): $(tail -n 1 "$f")" ;;
    esac
done
exit $r
