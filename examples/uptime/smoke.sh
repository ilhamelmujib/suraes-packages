#!/bin/sh
# Runs uptime as a user would: `../hello` is the website it watches, then it is stopped.
#
#     sh smoke.sh
#
# SURAES picks the compiler (default: `suraes` on PATH). `sh smoke.sh services` is the
# same run: uptime keeps its history in SQLite.
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
WORK=$(mktemp -d)
export HELLO_ADDR="${HELLO_ADDR:-127.0.0.1:18091}"
CLOSED="${UPTIME_CLOSED:-127.0.0.1:18092}"
"$SURAES" build >/dev/null
(cd ../hello && "$SURAES" build >/dev/null)
../hello/build/hello >"$WORK/hello.log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null || true; wait $PID 2>/dev/null || true; rm -rf "$WORK"' EXIT

fail() {
    echo "smoke: $*" >&2
    cat "$WORK/out" >&2 2>/dev/null || true
    exit 1
}

i=0
until curl -sf "http://$HELLO_ADDR/" >/dev/null 2>&1; do
    i=$((i + 1))
    [ $i -lt 100 ] || fail "hello did not start"
    sleep 0.1
done

cat >"$WORK/uptime.yaml" <<YAML
interval: 1
timeout: 1
failures: 2
targets:
  - name: hello
    url: http://$HELLO_ADDR/
    contains: Hello
  - name: hello-json
    url: http://$HELLO_ADDR/hello/Ana
    contains: '"Hello, Ana!"'
  - name: closed-port
    tcp: $CLOSED
YAML
P="./build/uptime --config $WORK/uptime.yaml --db $WORK/uptime.db"

# one round: the closed port is down, so the exit code is 1
if $P check >"$WORK/out" 2>&1; then fail "check: exit 0 with a target down"; fi
grep -q 'hello  *ok' "$WORK/out" || fail "check: hello is not ok"
grep -q 'closed-port  *FAIL' "$WORK/out" || fail "check: the closed port is not FAIL"

# rounds: one alert for the closed port (down after 2 failures), none for hello
$P watch --rounds 3 >"$WORK/out" 2>&1 || fail "watch"
[ "$(grep -c 'ALERT' "$WORK/out")" = 1 ] || fail "watch: not exactly one alert"
grep -q 'ALERT.*closed-port' "$WORK/out" || fail "watch: no alert for the closed port"

# hello goes away: two rounds later it is down
kill $PID
wait $PID 2>/dev/null || true
$P watch --rounds 2 >"$WORK/out" 2>&1 || fail "watch after stop"
grep -q 'ALERT.*hello' "$WORK/out" || fail "watch: no alert for hello stopped"

$P report >"$WORK/out" 2>&1 || fail "report"
grep -q 'hello .* 6 checks' "$WORK/out" || fail "report: hello has not 6 checks"

echo "ok    smoke: uptime"
