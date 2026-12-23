#!/bin/sh
# (temporary) finds where programs crash on Windows
src=$PWD/suraes/conformance/tests/misc/panicFreesOnce.sur
here=$PWD/.ci/crash
mkdir -p "$RUNNER_TEMP/c" && cd "$RUNNER_TEMP/c" || exit 1
suraes build "$src" -o p.exe
for f in a b c; do suraes build "$here/$f.sur" -o $f.exe; done
for f in p a b c; do
    n=0; bad=0
    while [ $n -lt 12 ]; do timeout 60 ./$f.exe > /dev/null 2> e.txt || { bad=$((bad + 1)); echo "$f: $? after $(wc -l < e.txt) lines"; }; n=$((n + 1)); done
    echo "$f: $bad of $n failed"
done
for f in p a b c; do
    n=0
    while [ $n -lt 12 ]; do
        timeout 60 gdb -q -batch -x "$(cygpath -m "$here/gdb.txt")" ./$f.exe < /dev/null > g.txt 2>&1
        if grep -q SIGSEGV g.txt; then echo "=== $f, run $n"; sed -n '/SIGSEGV/,$p' g.txt | grep -v 'New Thread\|exited with' | head -130; break; fi
        n=$((n + 1))
    done
done
exit 0
