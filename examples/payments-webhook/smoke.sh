#!/bin/sh
# Runs payments-webhook as a user would: an order, the gateway's webhooks (paid, the same
# again, a late failure, a forged refund, the refund), and what other services hear.
#
#     PAYMENTS_DATABASE_URL=postgres://… [NATS_URL=nats://…] sh smoke.sh
#     sh smoke.sh services          # EXAMPLE_PG_URL from .ci/examples.sh
#
# payments-webhook needs PostgreSQL: without a database URL this prints a note and does
# nothing. With NATS_URL the changes go to JetStream and `payments-webhook listen` must hear
# them; without it, the relay prints them. SURAES picks the compiler (default: `suraes`).
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
if [ "${1:-}" = services ]; then
    export PAYMENTS_DATABASE_URL="$EXAMPLE_PG_URL"
fi
if [ -z "${PAYMENTS_DATABASE_URL:-}" ]; then
    echo "smoke: skipped, PAYMENTS_DATABASE_URL is not set (payments-webhook needs PostgreSQL)"
    exit 0
fi
WORK=$(mktemp -d)
export PAYMENTS_ADDR="${PAYMENTS_ADDR:-127.0.0.1:18095}"
export PAYMENTS_WEBHOOK_SECRET="${PAYMENTS_WEBHOOK_SECRET:-whsec_c21va2Utc2VjcmV0LXNtb2tlLXNlY3JldC1zbW9rZQ==}"
PID=
LPID=
trap '[ -n "$PID" ] && kill $PID 2>/dev/null; [ -n "$LPID" ] && kill $LPID 2>/dev/null; wait 2>/dev/null; rm -rf "$WORK"' EXIT
fail() {
    echo "smoke: $*" >&2
    echo "--- server log" >&2
    cat "$WORK/log" >&2 || true
    exit 1
}

"$SURAES" build >/dev/null
T=./build/payments_webhook
$T migrate >"$WORK/log" 2>&1 || fail "migrate"
INV="INV-SMOKE-$(date +%s)-$$"
$T order "$INV" 150000 >>"$WORK/log" 2>&1 || fail "order"

if [ -n "${NATS_URL:-}" ]; then
    # a service on the other side, listening before anything happens
    $T listen --name "smoke-$$" >"$WORK/heard" 2>&1 &
    LPID=$!
fi
$T >>"$WORK/log" 2>&1 &
PID=$!
i=0
until curl -sf "http://$PAYMENTS_ADDR/health" >/dev/null 2>&1; do
    i=$((i + 1))
    [ $i -lt 100 ] || fail "the server did not start"
    kill -0 $PID 2>/dev/null || fail "the server stopped"
    sleep 0.1
done

$T gateway "http://$PAYMENTS_ADDR/webhooks/payments" "$INV" 150000 >"$WORK/sent" 2>&1 || fail "gateway: $(cat "$WORK/sent")"
expect() {
    grep -q "^$1:.*-> $2" "$WORK/sent" || fail "gateway: $1 is not $2: $(cat "$WORK/sent")"
}
expect "the payment" '200 {"outcome":"paid"}'
expect "the gateway sends it again" '200 {"outcome":"duplicate"}'
expect "an older attempt, late" '200 {"outcome":"ignored: late: the order is paid"}'
expect "a forged refund" '401'
expect "the refund" '200 {"outcome":"refunded"}'

out=$(curl -s "http://$PAYMENTS_ADDR/orders/$INV")
case $out in *'"status":"refunded"'*) ;; *) fail "GET /orders/$INV: $out" ;; esac

# the relay publishes both changes, and nothing waits in the outbox
i=0
until curl -s "http://$PAYMENTS_ADDR/health" | grep -q '"outboxWaiting":"0"'; do
    i=$((i + 1))
    [ $i -lt 100 ] || fail "the outbox did not empty: $(curl -s "http://$PAYMENTS_ADDR/health")"
    sleep 0.1
done
if [ -n "${NATS_URL:-}" ]; then
    i=0
    until [ "$(grep -c "\"invoice\":\"$INV\"" "$WORK/heard")" = 2 ]; do
        i=$((i + 1))
        [ $i -lt 100 ] || fail "listen did not hear both changes: $(cat "$WORK/heard")"
        sleep 0.1
    done
    grep -q "^payments.paid .*$INV" "$WORK/heard" || fail "listen: no payments.paid"
    grep -q "^payments.refunded .*$INV" "$WORK/heard" || fail "listen: no payments.refunded"
else
    [ "$(grep -c "^publish payments\..*\"invoice\":\"$INV\"" "$WORK/log")" = 2 ] || fail "the relay did not print both changes"
fi
$T dead >"$WORK/dead" 2>&1 || fail "dead"
grep -q "^0 dead letters" "$WORK/dead" || fail "dead: $(cat "$WORK/dead")"

echo "ok    smoke: payments-webhook"
