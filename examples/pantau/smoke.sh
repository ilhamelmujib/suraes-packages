#!/bin/sh
# Runs pantau as a user would: `../hello` is the website it watches, then it is stopped.
#
#     sh smoke.sh
#
# SURAES picks the compiler (default: `suraes` on PATH). `sh smoke.sh services` is the
# same run: pantau keeps its history in SQLite.
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
WORK=$(mktemp -d)
export HELLO_ADDR="${HELLO_ADDR:-127.0.0.1:18091}"
CLOSED="${PANTAU_CLOSED:-127.0.0.1:18092}"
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

cat >"$WORK/pantau.yaml" <<YAML
interval: 1
timeout: 1
failures: 2
targets:
  - name: hello
    url: http://$HELLO_ADDR/
    contains: Halo
  - name: hello-json
    url: http://$HELLO_ADDR/hello/Ana
    contains: '"Halo, Ana!"'
  - name: port-tertutup
    tcp: $CLOSED
YAML
P="./build/pantau --config $WORK/pantau.yaml --db $WORK/pantau.db"

# one round: the closed port is down, so the exit code is 1
if $P cek >"$WORK/out" 2>&1; then fail "cek: exit 0 with a target down"; fi
grep -q 'hello  *ok' "$WORK/out" || fail "cek: hello is not ok"
grep -q 'port-tertutup  *FAIL' "$WORK/out" || fail "cek: the closed port is not FAIL"

# rounds: one alert for the closed port (down after 2 failures), none for hello
$P jalan --rounds 3 >"$WORK/out" 2>&1 || fail "jalan"
[ "$(grep -c 'ALERT' "$WORK/out")" = 1 ] || fail "jalan: not exactly one alert"
grep -q 'ALERT.*port-tertutup' "$WORK/out" || fail "jalan: no alert for the closed port"

# hello goes away: two rounds later it is down
kill $PID
wait $PID 2>/dev/null || true
$P jalan --rounds 2 >"$WORK/out" 2>&1 || fail "jalan after stop"
grep -q 'ALERT.*hello' "$WORK/out" || fail "jalan: no alert for hello stopped"

$P laporan >"$WORK/out" 2>&1 || fail "laporan"
grep -q 'hello .* 6 checks' "$WORK/out" || fail "laporan: hello has not 6 checks"

echo "ok    smoke: pantau"
