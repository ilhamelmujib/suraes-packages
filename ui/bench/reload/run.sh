#!/bin/sh
# Times hot reload: copies the todo example to a scratch folder (never the repository), starts
# `app mcp` on it, edits src/main.sur RELOADS times and times each reload.
#
#     sh run.sh        (RELOADS=5; APP and SURAES point at the built tools)
set -eu
cd "$(dirname "$0")"
ROOT=$(cd ../../.. && pwd)
APP=${APP:-$ROOT/ui/tools/app/build/app}
SURAES=${SURAES:-suraes}
RELOADS=${RELOADS:-5}

if [ ! -x "$APP" ]; then
    (cd "$ROOT/ui/tools/app" && "$SURAES" build)
fi

work=$(mktemp -d "${TMPDIR:-/tmp}/uireload.XXXXXX")
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/todo/src"
cp "$ROOT/ui/examples/todo.sur" "$work/todo/src/main.sur"
cat > "$work/todo/suraes.toml" <<EOF
[package]
name = "reload_bench"
version = "0.1.0"
suraes = ">=0.7, <0.8"

[dependencies]
ui = { path = "$ROOT/ui" }
EOF

echo "project: $work/todo" >&2
python3 driver.py "$APP" "$work/todo" "$RELOADS"
