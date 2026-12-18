#!/bin/sh
# Every tool signs, then every tool verifies every token. Prints a table; exits 1 if a cell fails.
set -eu
cd "$(dirname "$0")"
HERE=$PWD
KEYS=$HERE/../keys
W=${INTEROP_WORK:-$HERE/work}
mkdir -p "$W/tokens" "$W/suraes/src"
SURAES=${SURAES:-suraes}

# Python
[ -d "$W/venv" ] || { python3 -m venv "$W/venv" && "$W/venv/bin/pip" install -q pyjwt cryptography; }
"$W/venv/bin/python" py_tool.py sign "$KEYS" "$W/tokens/py-pyjwt.json"
# Node
[ -d "$W/node/node_modules" ] || { mkdir -p "$W/node" && (cd "$W/node" && npm init -y >/dev/null && npm install jose jsonwebtoken >/dev/null 2>&1); }
cp node_tool.js "$W/node/node_tool.js"
(cd "$W/node" && node node_tool.js sign "$KEYS" "$W/tokens/node.json")
# Go
mkdir -p "$W/go" && cp go_tool.go "$W/go/main.go"
(cd "$W/go" && { [ -f go.mod ] || { go mod init interop >/dev/null 2>&1 && go get github.com/golang-jwt/jwt/v5 >/dev/null 2>&1; }; } && go build -o gotool . && ./gotool sign "$KEYS" "$W/tokens/go-golang-jwt.json")
# suraes
cat > "$W/suraes/suraes.toml" <<EOT
[package]
name = "jwtinterop"
version = "0.1.0"

[dependencies]
jwt = { path = "$HERE/../.." }
EOT
cp suraes_tool.sur "$W/suraes/src/main.sur"
(cd "$W/suraes" && "$SURAES" build >/dev/null && ./build/jwtinterop sign "$KEYS" "$W/tokens/suraes.json")

{
    "$W/venv/bin/python" py_tool.py verify "$KEYS" "$W/tokens"
    (cd "$W/node" && node node_tool.js verify "$KEYS" "$W/tokens")
    "$W/go/gotool" verify "$KEYS" "$W/tokens"
    "$W/suraes/build/jwtinterop" verify "$KEYS" "$W/tokens"
} > "$W/results.tsv"
cut -f1,2,4 "$W/results.tsv" | sort | uniq -c | sort -k2 | awk '{ printf "%s\n", $0 }' | head -60
bad=$(grep -c -v "	ok$" "$W/results.tsv" || true)
total=$(wc -l < "$W/results.tsv")
echo "cells: $total, failed: $bad"
[ "$bad" -eq 0 ]
