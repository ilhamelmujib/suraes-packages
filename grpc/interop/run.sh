#!/bin/sh
# Interop with grpc-go, both ways and over TLS: the suraes client against a grpc-go
# server (h2c, then TLS with a self-signed certificate) and the grpc-go client against
# the suraes server. Each side checks every kind of call (see suraes/src/main.sur and
# go/main.go). Needs go, and suraes (or SURAES).
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
(cd go && go build -o bin/interop .)
(cd suraes && $SURAES build >/dev/null)
TMP=$(mktemp -d)
pids=""
trap 'for p in $pids; do kill $p 2>/dev/null || true; done; rm -rf "$TMP"' EXIT

wait_port() {
    for _ in $(seq 1 100); do
        nc -z 127.0.0.1 "$1" 2>/dev/null && return 0
        sleep 0.05
    done
    echo "nothing listens on $1" >&2
    return 1
}

go/bin/interop server 127.0.0.1:50071 >"$TMP/go.log" 2>&1 & pids="$pids $!"
wait_port 50071
suraes/build/interop client 127.0.0.1:50071

go/bin/interop tls-server 127.0.0.1:50073 "$TMP/cert.pem" >"$TMP/gotls.log" 2>&1 & pids="$pids $!"
wait_port 50073
suraes/build/interop client 127.0.0.1:50073 "$TMP/cert.pem"

suraes/build/interop server 127.0.0.1:50072 >"$TMP/suraes.log" 2>&1 & pids="$pids $!"
wait_port 50072
go/bin/interop client 127.0.0.1:50072
echo "interop: ok"
