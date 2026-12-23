#!/bin/sh
# Runs the package's headless tests (`ui/tests/*_test.sur`) as Windows programs under Wine: each
# `@test fun name()` of a file is built into one program with a `main` that runs the test named
# by its argument, as `suraes test` does for the host, and every test runs in a process of its
# own. Tests that take fixtures as parameters are left out (the host's `suraes test` runs
# those). Prints `passed` and `failed` per file and the failing tests' output.
#
#     SURAES=/path/to/suraes sh ui/tools/windows/wintest.sh tests/basics_test.sur tests/edit_test.sur
set -u
here=$(cd "$(dirname "$0")" && pwd)
ui=$(cd "$here/../.." && pwd)
# shellcheck source=rig.sh
. "$here/rig.sh"
rig_up
cd "$ui" || exit 1
# Wine does not hand the PWD variable on, and fonts_test names its font files with it: the path
# then becomes `assets/./fonts/...`, which a link named assets (to the folder itself) answers
linked=""
if [ ! -e assets ]; then
    ln -s . assets
    linked=1
fi
trap 'rig_down; [ -z "$linked" ] || rm -f "$ui/assets"' EXIT
total_pass=0
total_fail=0
total_skip=0
for f in "$@"; do
    name=$(basename "$f" .sur)
    gen="src/zz_win_$name.sur"
    exe="$OUT/zz_win_$name.exe"
    names=$(awk '
        /^@test/ { t = 1; next }
        t && /^fun [A-Za-z0-9_]+\(\)/ { sub(/^fun /, ""); sub(/\(.*/, ""); print; t = 0; next }
        t && /^fun / { skipped++; t = 0 }
        END { if (skipped) print "#" skipped > "/dev/stderr" }' "$f" 2>"$OUT/skipped.txt")
    skip=$(tr -d '#\n' <"$OUT/skipped.txt")
    {
        cat "$f"
        echo
        echo "import std.env as suraes_wintest_env"
        echo "fun main() {"
        echo "    let a = suraes_wintest_env.args()"
        echo "    let k = if a.count > 1 { a[1] } else { \"\" }"
        for n in $names; do
            echo "    if k == \"$n\" { let _ = $n() }"
        done
        echo "}"
    } >"$gen"
    # shellcheck disable=SC2086
    if ! "$SURAES" build "$gen" --target x86_64-windows $RT -o "$exe" >"$OUT/zz_win_$name.build.log" 2>&1; then
        rm -f "$gen"
        echo "FAIL  $name: does not build for Windows (see $OUT/zz_win_$name.build.log)"
        head -20 "$OUT/zz_win_$name.build.log"
        total_fail=$((total_fail + 1))
        continue
    fi
    rm -f "$gen"
    pass=0
    bad=0
    for n in $names; do
        if sh_w "cd '$ui' && PWD='$ui' wine '$exe' $n" >"$OUT/zz_win_$name.$n.out" 2>&1; then
            pass=$((pass + 1))
            rm -f "$OUT/zz_win_$name.$n.out"
        else
            bad=$((bad + 1))
            echo "FAIL  $name: $n"
            head -8 "$OUT/zz_win_$name.$n.out"
        fi
    done
    echo "$name: $pass passed, $bad failed${skip:+, $skip with fixtures not run}"
    total_pass=$((total_pass + pass))
    total_fail=$((total_fail + bad))
    total_skip=$((total_skip + ${skip:-0}))
done
echo "windows (Wine): $total_pass passed, $total_fail failed, $total_skip not run"
[ "$total_fail" -eq 0 ]
