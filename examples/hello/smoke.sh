#!/bin/sh
# Runs hello as a user would and checks its two routes with curl.
#
#     sh smoke.sh
#
# SURAES picks the compiler (default: `suraes` on PATH). `sh smoke.sh services` is the
# same run: hello uses no database.
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
WORK=$(mktemp -d)
export HELLO_ADDR="${HELLO_ADDR:-127.0.0.1:18081}"
"$SURAES" build >/dev/null
./build/hello >"$WORK/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null || true; wait $PID 2>/dev/null || true; rm -rf "$WORK"' EXIT

fail() {
    echo "smoke: $*" >&2
    echo "--- server log" >&2
    cat "$WORK/log" >&2
    exit 1
}

i=0
until curl -sf "http://$HELLO_ADDR/" >/dev/null 2>&1; do
    i=$((i + 1))
    [ $i -lt 100 ] || fail "the server did not start"
    kill -0 $PID 2>/dev/null || fail "the server stopped"
    sleep 0.1
done

out=$(curl -s "http://$HELLO_ADDR/")
[ "$out" = "Hello, world!" ] || fail "GET /: $out"
out=$(curl -s "http://$HELLO_ADDR/hello/Ana")
[ "$out" = '{"message":"Hello, Ana!"}' ] || fail "GET /hello/Ana: $out"
code=$(curl -s -o /dev/null -w '%{http_code}' "http://$HELLO_ADDR/nope")
[ "$code" = 404 ] || fail "GET /nope: status $code"

echo "ok    smoke: hello"
