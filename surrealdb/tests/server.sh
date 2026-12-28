#!/bin/sh
# Starts a SurrealDB in memory, on 127.0.0.1:8954 only, and runs the tests with it.
# In the package folder: SURREAL=/path/to/surreal sh tests/server.sh
set -eu
port=8954
"${SURREAL:-surreal}" start --no-banner --log error --username root --password secret --bind 127.0.0.1:$port memory &
pid=$!
trap 'kill $pid 2>/dev/null; wait $pid 2>/dev/null || true' EXIT INT TERM
n=0
until curl -s -m 5 -o /dev/null "http://127.0.0.1:$port/health"; do
    n=$((n + 1))
    [ $n -lt 60 ] || exit 1
    sleep 0.5
done
SURREAL_URL="ws://127.0.0.1:$port" "${SURAES:-suraes}" test
