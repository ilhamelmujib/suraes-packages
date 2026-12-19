#!/bin/sh
# Starts RabbitMQ with a TLS listener for the TLS tests, with certificates made here:
#
#     sh tests/broker/start-tls.sh /tmp/amqp-tls      # then:
#     AMQPS_URL=amqps://guest:guest@localhost:35671/ AMQP_CA=/tmp/amqp-tls/ca.pem suraes test
#
# The container is `suraes-amqp-tls`, on port 35671; `docker rm -f suraes-amqp-tls` removes it.
set -eu
dir=${1:?usage: start-tls.sh <folder for the certificates>}
mkdir -p "$dir"
cd "$dir"
openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=suraes test CA" \
    -keyout ca.key -out ca.pem 2>/dev/null
openssl req -newkey rsa:2048 -nodes -subj "/CN=localhost" -keyout server.key -out server.csr 2>/dev/null
printf 'subjectAltName=DNS:localhost,IP:127.0.0.1\n' > san.ext
openssl x509 -req -in server.csr -CA ca.pem -CAkey ca.key -CAcreateserial -days 30 \
    -extfile san.ext -out server.pem 2>/dev/null
chmod 644 server.key
cat > rabbitmq.conf <<CONF
loopback_users.guest = false
listeners.tcp = none
listeners.ssl.default = 5671
ssl_options.cacertfile = /certs/ca.pem
ssl_options.certfile = /certs/server.pem
ssl_options.keyfile = /certs/server.key
ssl_options.verify = verify_none
ssl_options.fail_if_no_peer_cert = false
CONF
docker rm -f suraes-amqp-tls >/dev/null 2>&1 || true
docker run -d --name suraes-amqp-tls -p 35671:5671 -v "$PWD:/certs:ro" \
    -v "$PWD/rabbitmq.conf:/etc/rabbitmq/conf.d/90-tls.conf:ro" rabbitmq:4 >/dev/null
echo "waiting for the broker…"
i=0
until docker logs suraes-amqp-tls 2>&1 | grep -q "Server startup complete"; do
    i=$((i + 1))
    [ $i -gt 60 ] && { echo "the broker did not start"; exit 1; }
    sleep 1
done
echo "ready: amqps://guest:guest@localhost:35671/ (CA: $dir/ca.pem)"
