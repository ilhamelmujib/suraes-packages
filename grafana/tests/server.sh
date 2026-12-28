#!/bin/sh
# Runs the tests with a Grafana of their own, on this machine only (port 8990).
# It needs the folder of an unpacked Grafana. In the package folder: GRAFANA_HOME=~/grafana-13.4.1 sh tests/server.sh
set -eu
home=${GRAFANA_HOME:?the folder of Grafana}
dir=$(mktemp -d "${TMPDIR:-/tmp}/suraes-grafana.XXXXXX")
GF_PATHS_DATA=$dir/data GF_PATHS_LOGS=$dir/logs GF_SERVER_HTTP_ADDR=127.0.0.1 GF_SERVER_HTTP_PORT=8990 GF_SECURITY_ADMIN_PASSWORD=secret \
    GF_ANALYTICS_REPORTING_ENABLED=false GF_ANALYTICS_CHECK_FOR_UPDATES=false GF_ANALYTICS_CHECK_FOR_PLUGIN_UPDATES=false GF_PLUGINS_PREINSTALL_DISABLED=true \
    "$home/bin/grafana" server --homepath "$home" > "$dir/log" 2>&1 &
pid=$!
end() {
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
    rm -rf "$dir"
}
trap end EXIT INT TERM
n=0
until curl -s -f -m 5 -o /dev/null http://127.0.0.1:8990/api/health; do
    n=$((n + 1))
    [ $n -lt 90 ] || { cat "$dir/log"; exit 1; }
    sleep 1
done
GRAFANA_TEST="http://127.0.0.1:8990" "${SURAES:-suraes}" test
