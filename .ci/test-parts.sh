#!/bin/sh
# Runs the tests of the package or example in the current folder, `PARTS` files at a time (default 4), and
# the ones that measure time (perf_test.sur) alone afterwards. Each file has a process of its
# own: the compiler builds every test file as a program anyway, and what one build took of
# memory is given back before the next. Prints the sum of the tests, and everything a failed
# file said. TESTS=2/3 runs the second of three parts of the files.
set -eu
SURAES=${SURAES:-suraes}
PARTS=${PARTS:-4}
export SURAES
logs=$(mktemp -d)
trap 'rm -rf "$logs"' EXIT
export logs

one='n=$(basename "$1" .sur)
"$SURAES" test "$1" > "$logs/$n" 2>&1 || touch "$logs/$n.failed"'

part=${TESTS:-1/1}
files=$(ls tests/*_test.sur | awk -v i="${part%/*}" -v n="${part#*/}" 'NR % n == i - 1')
count=$(echo "$files" | wc -l)
echo "$files" | grep -v /perf_test | xargs -P "$PARTS" -n 1 sh -c "$one" sh
! echo "$files" | grep -q /perf_test || sh -c "$one" sh tests/perf_test.sur

r=0
ran=0
for f in "$logs"/*; do
    case $f in
        *.failed) r=1; echo "failed: $(basename "${f%.failed}")"; cat "${f%.failed}" ;;
        *) ran=$((ran + 1)) ;;
    esac
done
if [ "$ran" -ne "$count" ]; then
    echo "only $ran of $count test files ran"
    r=1
fi
cat "$logs"/*_test | awk -v n="$ran" '/^[0-9]+ passed, [0-9]+ failed/ { p += $1; f += $3 }
    END { printf "%d files: %d passed, %d failed\n", n, p, f }'
exit $r
