#!/bin/sh
# Builds and starts the demo server, signs in the way the app does, and walks through the API.
#
#     sh smoke.sh                                          a server of its own
#     sh smoke.sh http://127.0.0.1:8090 photo.jpg clip.mp4 one that runs already; the files,
#                                                          if any, are posted
#
# Needs curl and openssl.
set -eu
[ "${1:-}" = services ] && exit 0 # (nothing here uses PostgreSQL or Redis)
SURAES=${SURAES:-suraes}
here=$(cd "$(dirname "$0")" && pwd)
if [ $# -gt 0 ]; then
    base=$1
    shift
else
    work=$(mktemp -d)
    pid=
    trap '[ -z "$pid" ] || { kill "$pid"; wait "$pid" || true; } 2>/dev/null; rm -rf "$work"' EXIT
    port=$((20000 + $$ % 20000))
    base=http://127.0.0.1:$port
    (cd "$here/server" && "$SURAES" build src/main.sur -o "$work/server")
    VOICE_ADDR=127.0.0.1:$port VOICE_DATA="$work/data" "$work/server" > "$work/log" 2>&1 &
    pid=$!
    n=0
    until curl -fsS "$base/healthz" > /dev/null 2>&1; do
        n=$((n + 1))
        [ $n -lt 100 ] || { cat "$work/log"; echo "FAILED: the server did not start" >&2; exit 1; }
        sleep 0.1
    done
fi
fail() { echo "FAILED: $1" >&2; exit 1; }
# the value of the first "name":"value" in the text on standard input
field() { sed -n "s/.*\"$1\":\"\([^\"]*\)\".*/\1/p" | head -1; }

# sign in: the app keeps the verifier, the browser carries only its hash (RFC 7636)
verifier=$(openssl rand -hex 32)
challenge=$(printf %s "$verifier" | openssl dgst -sha256 -binary | openssl base64 | tr '+/' '-_' | tr -d '=\n')
pick=$(curl -fsS "$base/auth/start?challenge=$challenge" | tr '"' '\n' | grep '^/auth/pick' | head -1 | sed 's/&amp;/\&/g')
[ -n "$pick" ] || fail "the sign-in page has nobody to pick (is this the demo server?)"
back=$(curl -fsS -o /dev/null -w '%{redirect_url}' "$base$pick")
code=${back##*code=}
code=${code%%&*}
wrong=$(curl -sS -o /dev/null -w '%{http_code}' -H 'content-type: application/json' -d "{\"code\":\"$code\",\"verifier\":\"wrong\"}" "$base/v1/auth/exchange")
[ "$wrong" = 400 ] || fail "a wrong verifier was answered with $wrong"
# (a code is good for one try, so a new one)
back=$(curl -fsS -o /dev/null -w '%{redirect_url}' "$base$(curl -fsS "$base/auth/start?challenge=$challenge" | tr '"' '\n' | grep '^/auth/pick' | head -1 | sed 's/&amp;/\&/g')")
code=${back##*code=}
code=${code%%&*}
token=$(curl -fsS -H 'content-type: application/json' -d "{\"code\":\"$code\",\"verifier\":\"$verifier\"}" "$base/v1/auth/exchange" | field token)
[ -n "$token" ] || fail "no session"
ask() { curl -fsS -H "authorization: Bearer $token" "$@"; }
echo "signed in"

[ "$(curl -sS -o /dev/null -w '%{http_code}' "$base/v1/feed")" = 401 ] || fail "the feed is open to everyone"
ask "$base/v1/feed?limit=2" | grep -q '"next":"' || fail "no second page"
echo "feed"

ids=
for f in "$@"; do
    case $f in
        *.jpg) mime=image/jpeg ;;
        *.png) mime=image/png ;;
        *.mp4) mime=video/mp4 ;;
        *.wav) mime=audio/wav ;;
        *) fail "$f: not a .jpg, .png, .mp4 or .wav" ;;
    esac
    id=$(ask -F "file=@\"$f\";type=$mime" "$base/v1/media" | field id)
    [ -n "$id" ] || fail "$f was not taken"
    ids="$ids${ids:+,}\"$id\""
done
post=$(ask -H 'content-type: application/json' -d "{\"text\":\"Hello from smoke.sh\",\"media\":[$ids]}" "$base/v1/posts")
id=$(printf %s "$post" | sed 's/^{"id":"\([^"]*\)".*/\1/')
ask "$base/v1/feed?limit=1" | grep -q 'Hello from smoke.sh' || fail "the post is not on top"
url=$(printf %s "$post" | field url)
if [ -n "$url" ]; then
    # players ask for pieces
    [ "$(curl -sS -o /dev/null -w '%{http_code}' -H 'range: bytes=0-9' "$base$url")" = 206 ] || fail "a file does not come in pieces"
fi
echo "post $id"

ask -H 'content-type: application/json' -d '{"text":"Heard"}' "$base/v1/posts/$id/comments" > /dev/null
ask "$base/v1/posts/$id/comments" | grep -q '"Heard"' || fail "no comment"
ask -X PUT "$base/v1/posts/$id/like" | grep -q '"isLiked":true' || fail "no like"
echo "comment and like"

ask -X POST "$base/v1/auth/signout"
[ "$(curl -sS -o /dev/null -w '%{http_code}' -H "authorization: Bearer $token" "$base/v1/feed")" = 401 ] || fail "the session outlived the sign-out"
echo "ok"
