#!/bin/sh
# Runs the tests with a Pulsar of their own, on this machine only (ports 6650, 6651 and 8080), with deduplication, tokens and TLS.
# It needs Java and the folder of an unpacked Pulsar. In the package folder: PULSAR_HOME=~/apache-pulsar-5.0.2 sh tests/server.sh
set -eu
home=${PULSAR_HOME:?the folder of Pulsar}
dir=$(mktemp -d "${TMPDIR:-/tmp}/suraes-pulsar.XXXXXX")
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj /CN=localhost -addext "subjectAltName=DNS:localhost,IP:127.0.0.1" -keyout "$dir/key.pem" -out "$dir/cert.pem" 2>/dev/null
export PULSAR_MEM="-Xms256m -Xmx1g -XX:MaxDirectMemorySize=1g"
"$home/bin/pulsar" tokens create-secret-key --output "$dir/secret" > /dev/null
token=$("$home/bin/pulsar" tokens create --secret-key "file://$dir/secret" --subject tests | tail -1)
sed -e 's/^bindAddress=.*/bindAddress=127.0.0.1/' -e 's/^advertisedAddress=.*/advertisedAddress=localhost/' \
    -e '/^brokerDeduplicationEnabled=/d' -e '/^authenticationEnabled=/d' -e '/^authenticationProviders=/d' -e '/^tokenSecretKey=/d' \
    -e '/^brokerClientAuthentication/d' -e '/^brokerServicePortTls=/d' -e '/^tlsCertificateFilePath=/d' -e '/^tlsKeyFilePath=/d' "$home/conf/standalone.conf" > "$dir/conf"
cat >> "$dir/conf" <<END
brokerDeduplicationEnabled=true
authenticationEnabled=true
authenticationProviders=org.apache.pulsar.broker.authentication.AuthenticationProviderToken
tokenSecretKey=file://$dir/secret
brokerClientAuthenticationPlugin=org.apache.pulsar.client.impl.auth.AuthenticationToken
brokerClientAuthenticationParameters=token:$token
brokerServicePortTls=6651
tlsCertificateFilePath=$dir/cert.pem
tlsKeyFilePath=$dir/key.pem
END
pid=
start() {
    PULSAR_STANDALONE_CONF="$dir/conf" "$home/bin/pulsar" standalone -nfw -nss --metadata-dir "$dir/meta" --bookkeeper-dir "$dir/books" >> "$dir/log" 2>&1 &
    pid=$!
    n=0
    until curl -s -f -m 5 -o /dev/null -H "Authorization: Bearer $token" http://127.0.0.1:8080/admin/v2/namespaces/public/default; do
        n=$((n + 1))
        [ $n -lt 120 ] || { tail -50 "$dir/log"; exit 1; }
        sleep 1
    done
}
end() {
    [ -z "$pid" ] || { kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true; }
    rm -rf "$dir"
}
trap end EXIT INT TERM
start
export PULSAR_URL=pulsar://localhost:6650 PULSAR_TLS=pulsar+ssl://localhost:6651 PULSAR_TOKEN="$token" PULSAR_CERT="$dir/cert.pem"
"${SURAES:-suraes}" test
