# A broker for the tests

`tests/live_test.sur`, `live_v5_test.sur` and `live_net_test.sur` run against a broker and pass
without doing anything when none answers. `start.sh` starts a Mosquitto 2 with every listener
they use (plain 18830, TLS 18831, WebSocket 18832, WebSocket over TLS 18833, a login `alice` /
`secret` on 18834) and a certificate authority of its own:

```sh
sh tests/broker/start.sh /tmp/mqtt-broker        # prints the exports
export MQTT_ADDR=127.0.0.1:18830 MQTT_CA=/tmp/mqtt-broker/ca.pem
suraes test
sh tests/broker/start.sh stop /tmp/mqtt-broker
```

With Docker, the same broker without the TLS listeners (`eclipse-mosquitto:2` with a
`listener 1883` / `allow_anonymous true` file) runs the plain tests:
`docker run -d --name suraes-mqtt-test -p 18830:1883 -v "$PWD/tests/broker/docker.conf:/mosquitto/config/mosquitto.conf" eclipse-mosquitto:2`.

| Variable | Default | |
|---|---|---|
| `MQTT_ADDR` | `127.0.0.1:18830` | plain TCP listener |
| `MQTT_TLS_ADDR` | `mqtts://localhost:18831` | TLS listener |
| `MQTT_CA` | (none: the TLS tests are skipped) | PEM file of the CA that signed the broker's certificate |
| `MQTT_WS_URL` | `ws://127.0.0.1:18832` | WebSocket listener |
| `MQTT_WSS_URL` | `wss://localhost:18833` | WebSocket over TLS |
| `MQTT_AUTH_ADDR` | `127.0.0.1:18834` | a listener that wants `alice` / `secret` |

Other brokers work for the tests that do not need what they lack (shared subscriptions, retain
handling and topic aliases are MQTT 5.0 features some brokers leave out).
