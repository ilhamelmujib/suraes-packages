#!/bin/sh
# Runs the helpdesk as a user would and checks one whole support conversation with curl:
#
#     HELPDESK_DATABASE_URL=postgres://… sh smoke.sh
#     sh smoke.sh services          # EXAMPLE_PG_URL and EXAMPLE_REDIS_URL from .ci/examples.sh
#
# The helpdesk needs PostgreSQL: without a database URL this prints a note and does
# nothing. With `services` the events go through Redis and the jobs run in a worker
# process of their own (`helpdesk worker`), as with several instances.
# SURAES picks the compiler (default: `suraes` on PATH). Exits non-zero on the first
# answer that is not the one expected, and prints the server's log.
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
if [ "${1:-}" = services ]; then
    export HELPDESK_DATABASE_URL="$EXAMPLE_PG_URL" HELPDESK_REDIS_URL="$EXAMPLE_REDIS_URL"
fi
if [ -z "${HELPDESK_DATABASE_URL:-}" ]; then
    echo "smoke: skipped, HELPDESK_DATABASE_URL is not set (the helpdesk needs PostgreSQL)"
    exit 0
fi
WORK=$(mktemp -d)
export HELPDESK_ADDR="${HELPDESK_ADDR:-127.0.0.1:18090}"
export HELPDESK_JWT_SECRET="${HELPDESK_JWT_SECRET:-smoke-secret-smoke-secret-smoke-secret}"
# attachments in a folder of its own; e-mails printed to the log, at once
export HELPDESK_FILES="file:$WORK/files" HELPDESK_EMAIL_DELAY=0
PID=
WPID=
trap '[ -n "$PID" ] && kill $PID 2>/dev/null; [ -n "$WPID" ] && kill $WPID 2>/dev/null; wait 2>/dev/null; rm -rf "$WORK"' EXIT
fail() {
    echo "smoke: $*" >&2
    echo "--- server log" >&2
    cat "$WORK/log" >&2 || true
    exit 1
}

"$SURAES" build >/dev/null
# the deploy steps: migrate (twice: nothing to do the second time), then seed
./build/helpdesk migrate >"$WORK/log" 2>&1 || fail "migrate"
./build/helpdesk migrate >>"$WORK/log" 2>&1 || fail "migrate again"
./build/helpdesk seed >>"$WORK/log" 2>&1 || fail "seed"
if [ "${1:-}" = services ]; then
    HELPDESK_WORKER=off ./build/helpdesk >>"$WORK/log" 2>&1 &
    PID=$!
    ./build/helpdesk worker >>"$WORK/log" 2>&1 &
    WPID=$!
else
    ./build/helpdesk >>"$WORK/log" 2>&1 &
    PID=$!
fi
BASE="http://$HELPDESK_ADDR"
API="$BASE/api"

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

# token: the "token" of the last answer
token() {
    printf '%s' "$OUT" | sed -n 's/.*"token":"\([^"]*\)".*/\1/p'
}

i=0
until curl -sf "$API/health" >/dev/null 2>&1; do
    i=$((i + 1))
    [ $i -lt 100 ] || fail "the server did not start"
    kill -0 $PID 2>/dev/null || fail "the server stopped"
    sleep 0.1
done

# the pages are served
curl -sf "$BASE/" | grep -q 'Helpdesk' || fail "no inbox page"
curl -sf "$BASE/widget.html" | grep -q 'widget' || fail "no widget page"

# wait_for PATH TEXT: until the answer to GET PATH contains TEXT (5 s at most)
wait_for() {
    i=0
    until call GET "$1" 200 && case $OUT in *"$2"*) true ;; *) false ;; esac; do
        i=$((i + 1))
        [ $i -lt 50 ] || fail "GET $1: no $2 in: $OUT"
        sleep 0.1
    done
}

# a customer writes from the shop's site (widget key `demo`, from seed)
TOKEN=
call POST /widget/demo/conversations 201 '{"name": "Carol", "email": "carol@example.com", "message": "My parcel has not arrived"}'
has '"status":"open"'
CUSTOMER=$(token)
ID=$(printf '%s' "$OUT" | sed -n 's/.*"conversation":{"id":\([0-9]*\).*/\1/p')
[ -n "$ID" ] || fail "no conversation id in: $OUT"
call POST /widget/nope/conversations 404 '{"name": "X", "email": "x@x.test", "message": "hello"}'

# an agent signs in, sees it, and answers: the conversation is theirs and pending
call POST /auth/login 401 '{"email": "ana@shop.test", "password": "wrong"}'
call POST /auth/login 200 '{"email": "ana@shop.test", "password": "secret123"}'
AGENT=$(token)
TOKEN=$AGENT
call GET /me 200
has '"name":"Example Shop"'
call GET "/conversations?status=open" 200
has "My parcel has not arrived"
call POST "/conversations/$ID/messages" 201 '{"body": "We will check right away"}'
call GET "/conversations/$ID" 200
has '"status":"pending"'
has '"assigneeName":"Ana"'

# the worker (inline) e-mails the reply, with a link back into the conversation
i=0
until grep -q "mail to Carol <carol@example.com>: Re: My parcel has not arrived" "$WORK/log"; do
    i=$((i + 1))
    [ $i -lt 50 ] || fail "the reply was not e-mailed"
    sleep 0.1
done
grep -q "widget.html?key=demo#token=" "$WORK/log" || fail "no link in the e-mail"

# the customer sends a photo (a PNG of 2×2): stored, then a thumbnail made by the worker
printf 'iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAFklEQVR4nGNgYGioYGhgYKhoqKhoAAAVbgPhks7gqQAAAABJRU5ErkJggg==' | base64 -d >"$WORK/photo.png" 2>/dev/null ||
    printf 'iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAFklEQVR4nGNgYGioYGhgYKhoqKhoAAAVbgPhks7gqQAAAABJRU5ErkJggg==' | base64 -D >"$WORK/photo.png"
code=$(curl -s -o "$WORK/out" -w '%{http_code}' -X POST "$API/attachments" -H "authorization: Bearer $CUSTOMER" -F "file=@$WORK/photo.png;type=image/png")
[ "$code" = 201 ] || fail "upload: status $code: $(cat "$WORK/out")"
grep -q '"width":2' "$WORK/out" || fail "upload: $(cat "$WORK/out")"
code=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$API/attachments" -H "authorization: Bearer $CUSTOMER" -F "file=@smoke.sh;type=image/png")
[ "$code" = 415 ] || fail "a script sent as an image: status $code"
TOKEN=$AGENT
wait_for "/attachments?conversation=$ID" '"ready":true'
curl -sf "$API/attachments/$(printf '%s' "$OUT" | sed -n 's/.*"id":\([0-9]*\).*/\1/p' | head -1)/thumb?token=$AGENT" -o "$WORK/thumb" || fail "no thumbnail"
[ "$(head -c 3 "$WORK/thumb" | od -An -tx1 | tr -d ' ')" = ffd8ff ] || fail "the thumbnail is not a JPEG"

# the customer reads the answer and replies: open again
TOKEN=$CUSTOMER
call GET /widget/conversation 200
has "We will check right away"
call POST /widget/conversation/messages 201 '{"body": "Thank you"}'
call GET "/conversations/$ID" 403
TOKEN=$AGENT
call GET "/conversations/$ID" 200
has '"status":"open"'
call PATCH "/conversations/$ID" 200 '{"status": "resolved"}'
has '"status":"resolved"'
call PATCH "/conversations/$ID" 422 '{"status": "closed"}'

# the knowledge base (seed: 4 articles): the widget shows one before a chat ...
TOKEN=
call GET "/help/demo?q=How%20many%20days%20after%20delivery%20can%20I%20return%20it%3F" 200
has "Returns and refunds"
# ... the customer asks anyway, and the agent gets a draft, as server-sent events
TOKEN=$CUSTOMER
call POST /widget/conversation/messages 201 '{"body": "How many days after delivery can I return it?"}'
TOKEN=$AGENT
call GET /articles 200
has '"title":"Shipping"'
curl -sN --max-time 10 "$API/drafts/$ID?token=$AGENT" >"$WORK/draft" || fail "no draft"
grep -q '^event: sources' "$WORK/draft" || fail "draft without sources: $(cat "$WORK/draft")"
grep -q '7' "$WORK/draft" || fail "draft without the answer: $(cat "$WORK/draft")"
grep -q '^data: true' "$WORK/draft" || fail "draft not done: $(cat "$WORK/draft")"
call POST /articles 201 '{"title": "Opening hours", "body": "Our team answers chat every day from 8 am to 10 pm."}'
call GET "/articles/search?q=opening%20hours%20chat" 200
has '"answerable":true'
has 'Opening hours'

# another company signs up and sees nothing of Example Shop
TOKEN=
call POST /auth/signup 201 '{"company": "Other Shop", "name": "Dana", "email": "dana@other.test", "password": "secret123"}'
TOKEN=$(token)
call GET /conversations 200
[ "$OUT" = "[]" ] || fail "another tenant sees: $OUT"
call GET /articles 200
[ "$OUT" = "[]" ] || fail "another tenant sees articles: $OUT"
call GET "/conversations/$ID" 404

# an agent is not an admin
TOKEN=$AGENT
call POST /agents 403 '{"name": "Eve", "email": "eve@shop.test", "password": "secret123"}'

# an assistant's token, and `helpdesk mcp` over stdio with it: the tools it offers, and
# the inbox through one of them (a client waits for the answer to initialize)
MCPTOKEN=$(./build/helpdesk token ana@shop.test 1 2>>"$WORK/log") || fail "helpdesk token"
{
    printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"smoke","version":"1"}}}'
    sleep 0.5
    printf '%s\n' '{"jsonrpc":"2.0","method":"notifications/initialized"}'
    printf '%s\n' '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
    printf '%s\n' '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"list_conversations","arguments":{"status":""}}}'
    sleep 1
} | HELPDESK_URL="$BASE" HELPDESK_TOKEN="$MCPTOKEN" ./build/helpdesk mcp >"$WORK/mcp" 2>>"$WORK/log" || fail "helpdesk mcp"
grep -q '"name":"reply"' "$WORK/mcp" || fail "mcp: no tools: $(cat "$WORK/mcp")"
grep -q 'Carol <carol@example.com>' "$WORK/mcp" || fail "mcp: no conversation: $(cat "$WORK/mcp")"

# a short load test, with the live events of the inbox
./build/helpdesk load "$BASE" --customers 3 --seconds 1 --token "$MCPTOKEN" >"$WORK/load" 2>&1 || fail "load: $(cat "$WORK/load")"
grep -q ', 0 errors' "$WORK/load" || fail "load: $(cat "$WORK/load")"

call GET /health 200
has '"jobsFailed":"0"'
echo "smoke: ok (helpdesk on $HELPDESK_ADDR${HELPDESK_REDIS_URL:+, events through Redis})"
