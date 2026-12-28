#!/bin/sh
# Runs the tests with Cloudflare's own simulator for KV and D1, the one of `wrangler dev`.
# It needs Node and npm, and listens on 127.0.0.1:8942 only. In the package folder: sh tests/simulator.sh
set -eu
port=8942
dir=$(mktemp -d "${TMPDIR:-/tmp}/suraes-cloudflare.XXXXXX")
pid=""
end() {
    if [ -n "$pid" ]; then
        pkill -P "$pid" 2>/dev/null || true
        kill "$pid" 2>/dev/null || true
        wait "$pid" 2>/dev/null || true
    fi
    rm -rf "$dir"
}
trap end EXIT INT TERM

cat > "$dir/wrangler.json" <<'J'
{"name": "tests", "main": "worker.js", "compatibility_date": "2026-10-01",
 "kv_namespaces": [{"binding": "KV", "id": "kv-one"}],
 "d1_databases": [{"binding": "DB", "database_name": "shop", "database_id": "db-one"}]}
J
echo 'export default { fetch() { return new Response("ready") } }' > "$dir/worker.js"
here=$PWD
cd "$dir"
npm install --silent --no-audit --no-fund --ignore-scripts wrangler@4 > npm.log 2>&1 || { cat npm.log; exit 1; }
HOME=$dir CI=1 WRANGLER_SEND_METRICS=false ./node_modules/.bin/wrangler dev --local --ip 127.0.0.1 --port $port > wrangler.log 2>&1 &
pid=$!
n=0
until curl -s -m 5 -o /dev/null "http://127.0.0.1:$port/"; do
    n=$((n + 1))
    [ $n -lt 60 ] || { cat wrangler.log; exit 1; }
    sleep 1
done
cd "$here"
CLOUDFLARE_SIMULATOR="http://127.0.0.1:$port/cdn-cgi/local/explorer/api" "${SURAES:-suraes}" test
