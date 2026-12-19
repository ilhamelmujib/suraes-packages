#!/bin/sh
# Runs notes-service as a user would and checks one whole session with curl:
#
#     sh smoke.sh                                   # SQLite in a temporary file, no cache
#     NOTES_DATABASE_URL=postgres://… NOTES_CACHE_URL=redis://… sh smoke.sh
#
# `sh smoke.sh services` uses EXAMPLE_PG_URL and EXAMPLE_REDIS_URL (set by
# .ci/examples.sh) for the database and the cache.
#
# CHECK_CACHE, when set, is a command that lists the cache keys matching its argument
# (`redis-cli -p 6379 --scan --pattern`): a note that was read must be in the cache.
#
# SURAES picks the compiler (default: `suraes` on PATH). Exits non-zero on the first
# answer that is not the one expected, and prints the server's log.
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
if [ "${1:-}" = services ]; then
    export NOTES_DATABASE_URL="$EXAMPLE_PG_URL" NOTES_CACHE_URL="$EXAMPLE_REDIS_URL"
fi
WORK=$(mktemp -d)
export NOTES_ADDR="${NOTES_ADDR:-127.0.0.1:18080}"
export NOTES_DATABASE_URL="${NOTES_DATABASE_URL:-sqlite:$WORK/notes.db}"
export NOTES_JWT_SECRET="${NOTES_JWT_SECRET:-smoke-secret-smoke-secret-smoke-secret}"
"$SURAES" build >/dev/null
./build/notes_service >"$WORK/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null || true; wait $PID 2>/dev/null || true; rm -rf "$WORK"' EXIT
API="http://$NOTES_ADDR/api"

fail() {
    echo "smoke: $*" >&2
    echo "--- server log" >&2
    cat "$WORK/log" >&2
    exit 1
}

# call METHOD PATH STATUS [BODY]: the body of the answer in $OUT
call() {
    code=$(curl -s -o "$WORK/out" -w '%{http_code}' -X "$1" "$API$2" \
        -H 'content-type: application/json' ${TOKEN:+-H "authorization: Bearer $TOKEN"} \
        ${4:+-d "$4"}) || fail "$1 $2: no answer"
    OUT=$(cat "$WORK/out")
    [ "$code" = "$3" ] || fail "$1 $2: status $code, expected $3: $OUT"
}

# has TEXT: the last answer contains TEXT
has() {
    case $OUT in
        *"$1"*) ;;
        *) fail "expected $1 in: $OUT" ;;
    esac
}

i=0
until curl -sf "$API/health" >/dev/null 2>&1; do
    i=$((i + 1))
    [ $i -lt 100 ] || fail "the server did not start"
    kill -0 $PID 2>/dev/null || fail "the server stopped"
    sleep 0.1
done

TOKEN=
EMAIL="smoke-$$-$(date +%s)@example.com"
CRED="{\"email\": \"$EMAIL\", \"password\": \"rahasia123\"}"
call POST /auth/register 201 "$CRED"
call POST /auth/register 409 "$CRED"
call POST /auth/login 401 "{\"email\": \"$EMAIL\", \"password\": \"salah-salah\"}"
call POST /auth/login 200 "$CRED"
TOKEN=$(printf '%s' "$OUT" | sed -n 's/.*"token":"\([^"]*\)".*/\1/p')
[ -n "$TOKEN" ] || fail "no token in: $OUT"

call POST /notes 201 '{"title": "  beli susu ", "body": "2 liter"}'
has '"title":"beli susu"'
ID=$(printf '%s' "$OUT" | sed -n 's/^{"id":\([0-9]*\).*/\1/p')
[ -n "$ID" ] || fail "no id in: $OUT"
call POST /notes 422 '{"title": "  "}'
has '"error":"a note needs a title"'
# a retried POST with the same Idempotency-Key gets the first answer, not a second note
KEY="smoke-$$"
keyed() {
    code=$(curl -s -o "$WORK/out" -D "$WORK/headers" -w '%{http_code}' -X POST "$API/notes" \
        -H 'content-type: application/json' -H "authorization: Bearer $TOKEN" \
        -H "idempotency-key: $KEY" -d "$1") || fail "POST /notes with a key: no answer"
    OUT=$(cat "$WORK/out")
    [ "$code" = "$2" ] || fail "POST /notes with a key: status $code, expected $2: $OUT"
}
keyed '{"title": "sekali saja"}' 201
FIRST=$OUT
keyed '{"title": "sekali saja"}' 201
[ "$OUT" = "$FIRST" ] || fail "the replay differs: $OUT vs $FIRST"
grep -qi '^idempotent-replayed: true' "$WORK/headers" || fail "no Idempotent-Replayed header"
keyed '{"title": "lain"}' 422
call GET "/notes/$ID" 200
call GET "/notes/$ID" 200
if [ -n "${CHECK_CACHE:-}" ]; then
    $CHECK_CACHE "notes:note:"*":$ID" | grep -q . || fail "note $ID is not in the cache"
fi
call PATCH "/notes/$ID" 200 '{"done": true}'
has '"done":true'
call GET "/notes/$ID" 200
has '"done":true'
call GET "/notes?limit=5" 200
has "\"id\":$ID"
call DELETE "/notes/$ID" 204
call GET "/notes/$ID" 404
TOKEN=
call GET /notes 401

echo "ok    smoke: $NOTES_DATABASE_URL${NOTES_CACHE_URL:+ + $NOTES_CACHE_URL}"
