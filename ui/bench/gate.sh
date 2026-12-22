#!/bin/sh
# Refuses a commit that makes the ui package slower or larger than the limits in
# docs/multiplatform/benchmarks.md#targets: 15% slower than the baseline, over an Alpha limit, or
# 3% more library with no line in ui/CHANGELOG.md saying what it buys.
#
#     sh gate.sh                      compare with baseline.txt, refuse over a limit
#     sh gate.sh --update             also write baseline.txt (only when nothing is refused)
#     sh gate.sh --update --note "what it buys"
#
# SKIP_RELOAD=1 leaves out hot reload (about 50 s); SKIP_SIZE=1 leaves out the library size.
set -eu
cd "$(dirname "$0")"
ROOT=$(cd ../.. && pwd)
SURAES=${SURAES:-suraes}
work=$(mktemp -d "${TMPDIR:-/tmp}/uigate.XXXXXX")
trap 'rm -rf "$work"' EXIT

OUT="$work/raw.txt" sh run.sh > "$work/run.txt" 2>&1 || { cat "$work/run.txt"; exit 1; }
sed -n 's/^\([a-z0-9_]*\) *\([0-9.]*\) ms$/\1 \2/p' "$work/run.txt" > "$work/current.txt"

if [ "${SKIP_RELOAD:-0}" != "1" ]; then
    line=$(RELOADS=${RELOADS:-5} sh reload/run.sh 2>/dev/null | head -1)
    name=$(echo "$line" | awk '{print $1}')
    value=$(echo "$line" | awk '{print $2}')
    if [ "$name" != "reload_ms" ] || [ -z "$value" ]; then
        echo "reload bench gave no answer: $line"
        exit 1
    fi
    echo "reload_ms $value" >> "$work/current.txt"
fi

if [ "${SKIP_SIZE:-0}" != "1" ]; then
    mkdir -p "$work/todo/src"
    cp "$ROOT/ui/examples/todo.sur" "$work/todo/src/main.sur"
    {
        echo "[package]"
        echo 'name = "gate_todo"'
        echo 'version = "0.1.0"'
        echo 'suraes = ">=0.7, <0.8"'
        echo ""
        echo "[dependencies]"
        echo "ui = { path = \"$ROOT/ui\" }"
    } > "$work/todo/suraes.toml"
    # the Android library needs the NDK; without one, measure this machine's object
    target=aarch64-android
    name=todo_android_lib
    out=todo.so
    if [ -z "${ANDROID_NDK_HOME:-}" ] && [ -z "${ANDROID_HOME:-}" ]; then
        target=aarch64-macos
        name=todo_macos_lib
        out=todo.o
    fi
    (cd "$work/todo" && "$SURAES" build --lib --target "$target" -o "$out" >/dev/null)
    echo "$name $(stat -f %z "$work/todo/$out")" >> "$work/current.txt"
fi

if [ ! -f baseline.txt ]; then
    echo "no baseline.txt: run 'sh gate.sh --update' once and commit it"
    exit 1
fi

python3 gate.py baseline.txt "$work/current.txt" --changelog "$ROOT/ui/CHANGELOG.md" "$@"
