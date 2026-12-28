#!/bin/sh
# Runs the tests with a Keycloak of their own, on this machine only (ports 8960 and 8961).
# It needs Java 21 and the folder of an unpacked Keycloak. In the package folder: KEYCLOAK_HOME=~/keycloak-26.8.4 sh tests/server.sh
set -eu
home=${KEYCLOAK_HOME:?the folder of Keycloak}
dir=$(mktemp -d "${TMPDIR:-/tmp}/suraes-keycloak.XXXXXX")
cp -R "$home/." "$dir/"
rm -rf "$dir/data"
KC_BOOTSTRAP_ADMIN_USERNAME=admin KC_BOOTSTRAP_ADMIN_PASSWORD=secret \
    "$dir/bin/kc.sh" start-dev --http-host=127.0.0.1 --http-port=8960 --http-management-port=8961 > "$dir/log" 2>&1 &
pid=$!
end() {
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
    rm -rf "$dir"
}
trap end EXIT INT TERM
n=0
until curl -s -f -m 5 -o /dev/null http://127.0.0.1:8960/realms/master; do
    n=$((n + 1))
    [ $n -lt 90 ] || { cat "$dir/log"; exit 1; }
    sleep 1
done
KEYCLOAK_TEST="http://127.0.0.1:8960" "${SURAES:-suraes}" test
