#!/bin/sh
# Builds toko-mcp and talks to it over stdio as an MCP client does (initialize, wait,
# then calls), on a database made for the run. `sh smoke.sh services` is the same run:
# it uses no server. SURAES picks the compiler (default: `suraes` on PATH).
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
"$SURAES" build >/dev/null

{
    echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"smoke","version":"1"}}}'
    sleep 1
    echo '{"jsonrpc":"2.0","method":"notifications/initialized"}'
    echo '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"cek_pesanan","arguments":{"nomor":"INV-1001"}}}'
    echo '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"ajukan_retur","arguments":{"nomor":"INV-1001","alasan":"kekecilan"}}}'
    echo '{"jsonrpc":"2.0","id":4,"method":"resources/read","params":{"uri":"toko://kebijakan/retur"}}'
    sleep 1
} | ./build/toko_mcp --db "$WORK/toko.db" >"$WORK/out"

expect() {
    grep -q "$1" "$WORK/out" || { echo "smoke: expected $1 in:" >&2; cat "$WORK/out" >&2; exit 1; }
}
expect '"serverInfo":{"name":"toko"'
expect '"statusText":"Sudah diterima"'
expect 'retur untuk INV-1001 diajukan'
expect 'Kebijakan retur'
[ "$(wc -l <"$WORK/out")" -eq 4 ] || { echo "smoke: not 4 answers:" >&2; cat "$WORK/out" >&2; exit 1; }
echo "ok    smoke: toko-mcp over stdio"
