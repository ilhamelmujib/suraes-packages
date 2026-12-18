#!/bin/sh
# Starts a Mosquitto broker for `suraes test` with the listeners the tests use, in a folder of
# its own (default: a new one in $TMPDIR), and prints what to export.
#
#     sh tests/broker/start.sh [folder]      # start
#     sh tests/broker/start.sh stop [folder] # stop
#
# Needs `mosquitto` (brew install mosquitto, apt install mosquitto) and `openssl`.
set -eu
if [ "${1:-}" = "stop" ]; then
    D=${2:?folder}
    [ -f "$D/mosquitto.pid" ] && kill "$(cat "$D/mosquitto.pid")" && rm -f "$D/mosquitto.pid"
    exit 0
fi
D=${1:-$(mktemp -d)}
mkdir -p "$D"
cd "$D"
MOSQ=${MOSQUITTO:-$(command -v mosquitto || true)}
if [ -z "$MOSQ" ] && command -v brew >/dev/null 2>&1; then
    MOSQ=$(brew --prefix mosquitto)/sbin/mosquitto
fi
PASSWD=${MOSQUITTO_PASSWD:-$(command -v mosquitto_passwd || true)}
if [ -z "$PASSWD" ] && command -v brew >/dev/null 2>&1; then
    PASSWD=$(brew --prefix mosquitto)/bin/mosquitto_passwd
fi
[ -x "$MOSQ" ] || { echo "no mosquitto: install it or set MOSQUITTO=/path/to/mosquitto" >&2; exit 1; }
if [ ! -f ca.pem ]; then
    openssl req -x509 -newkey rsa:2048 -nodes -keyout ca.key -out ca.pem -days 30 -subj "/CN=suraes-mqtt-test-ca" 2>/dev/null
    openssl req -newkey rsa:2048 -nodes -keyout server.key -out server.csr -subj "/CN=localhost" 2>/dev/null
    printf "subjectAltName=DNS:localhost,IP:127.0.0.1\nbasicConstraints=CA:FALSE\nkeyUsage=digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\n" > ext.cnf
    openssl x509 -req -in server.csr -CA ca.pem -CAkey ca.key -CAcreateserial -out server.pem -days 30 -extfile ext.cnf 2>/dev/null
fi
"$PASSWD" -b -c pw.txt alice secret >/dev/null 2>&1
cat > mosquitto.conf <<CONF
per_listener_settings true
max_inflight_messages 0
max_queued_messages 0
persistence false
log_dest stderr
log_type error

# plain TCP
listener 18830 127.0.0.1
allow_anonymous true

# TLS
listener 18831 127.0.0.1
cafile $PWD/ca.pem
certfile $PWD/server.pem
keyfile $PWD/server.key
allow_anonymous true

# WebSocket
listener 18832 127.0.0.1
protocol websockets
allow_anonymous true

# WebSocket over TLS
listener 18833 127.0.0.1
protocol websockets
cafile $PWD/ca.pem
certfile $PWD/server.pem
keyfile $PWD/server.key
allow_anonymous true

# a login: alice / secret
listener 18834 127.0.0.1
allow_anonymous false
password_file $PWD/pw.txt
CONF
"$MOSQ" -c mosquitto.conf >mosquitto.log 2>&1 &
echo $! > mosquitto.pid
sleep 1
echo "export MQTT_ADDR=127.0.0.1:18830 MQTT_CA=$PWD/ca.pem"
echo "# stop it with: sh tests/broker/start.sh stop $D"
