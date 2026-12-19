#!/bin/sh
# Runs tanya-dokumen as a user would, with the fake model, and checks it with curl: the
# documents of docs/ are in, a question is answered from the right one (as JSON and as a
# stream of server-sent events), and a question they cannot answer is refused.
#
#     sh smoke.sh                       # store in memory
#     sh smoke.sh services              # PostgreSQL + pgvector at EXAMPLE_PG_URL
#
# SURAES picks the compiler (default: `suraes` on PATH).
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
if [ "${1:-}" = services ]; then
    export TANYA_DATABASE_URL="$EXAMPLE_PG_URL"
fi
WORK=$(mktemp -d)
export TANYA_ADDR="${TANYA_ADDR:-127.0.0.1:18082}"
export TANYA_LLM=fake
"$SURAES" build >/dev/null
./build/tanya_dokumen >"$WORK/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null || true; wait $PID 2>/dev/null || true; rm -rf "$WORK"' EXIT
URL="http://$TANYA_ADDR"

fail() {
    echo "smoke: $*" >&2
    echo "--- server log" >&2
    cat "$WORK/log" >&2
    exit 1
}
has() {
    case $2 in
        *"$1"*) ;;
        *) fail "expected $1 in: $2" ;;
    esac
}

i=0
until curl -sf "$URL/api/health" >/dev/null 2>&1; do
    i=$((i + 1))
    [ $i -lt 100 ] || fail "the server did not start"
    kill -0 $PID 2>/dev/null || fail "the server stopped"
    sleep 0.1
done

has '"name":"retur.md"' "$(curl -s "$URL/api/documents")"
has '<title>Tanya dokumen</title>' "$(curl -s "$URL/")"

out=$(curl -s -X POST "$URL/api/ask" -d '{"question": "Berapa hari batas waktu retur?"}')
has '"answered":true' "$out"
has 'Menurut retur.md' "$out"
out=$(curl -s -X POST "$URL/api/ask" -d '{"question": "Siapa presiden pertama Indonesia?"}')
has '"answered":false' "$out"

out=$(curl -sN "$URL/api/ask/stream?q=Kapan%20dana%20pengembalian%20masuk%3F")
has 'event: sources' "$out"
has 'event: piece' "$out"
has 'event: done' "$out"
has 'data: true' "$out"

echo "ok    smoke: ${TANYA_DATABASE_URL:-memory}"
