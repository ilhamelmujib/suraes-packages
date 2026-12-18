# Benchmarks

The same workloads with each client, against one broker (default `127.0.0.1:18836`, `MQTT_ADDR`).
Each program takes the workload as its argument and prints one line,
`RESULT workload=… n=… secs=…` (and microseconds for the round trip); `run.py` runs each
workload in a process of its own, `/usr/bin/time -l` gives the memory and the CPU time.

| Workload | What it does |
|---|---|
| `startup` | connect, publish one message of QoS 1 and wait for its acknowledgement |
| `pub-q0-small`, `pub-q0-1k` | 2,000,000 publishes of 16 bytes (500,000 of 1,024) of QoS 0 to a topic nobody listens to, then wait until they are written |
| `pub-q1-small`, `pub-q1-1k` | 500,000 of 16 bytes (200,000 of 1,024) of QoS 1, until every one is acknowledged |
| `pub-q2-small`, `pub-q2-1k` | 200,000 of 16 bytes (100,000 of 1,024) of QoS 2, until every one is completed |
| `pubsub-q0-small`, `pubsub-q0-1k` | 500,000 messages of 16 bytes (200,000 of 1,024) of QoS 0 from one connection to a subscriber on another, until the subscriber has them all |
| `pubsub-q1-small`, `pubsub-q1-1k` | 300,000 of 16 bytes (100,000 of 1,024) the same way at QoS 1 |
| `rtt-q0`, `rtt-q1` | 20,000 round trips, one at a time, each timed: publish to a topic the same connection subscribes to, wait for the message to come back; 1,000 before them to warm up |
| `conns` | 1,000 clients connect at once, are held for half a second, and disconnect |

paho-mqtt (Python) runs a tenth of the messages of the throughput workloads, to keep the run short;
the rates are per second all the same.

Every client has an in-flight window of 1,000 messages: `SetInflight(1000)` in rumqttc,
`max_inflight_messages_set(1000)` in paho-mqtt, the library's default (1,000, the receive
maximum of the broker) in suraes; paho.mqtt.golang and mqtt.js have no such setting, so mqtt.js
keeps 1,000 outstanding by waiting for the acknowledgements in the program, and paho.mqtt.golang
publishes with no window at all (as its documentation shows). eclipse/paho.golang's `Publish` waits for the
acknowledgement itself, so its program publishes from 100 goroutines. Subscriptions are allowed to
buffer all the messages of the run in every client.

## The broker

A throughput benchmark of a client needs a broker that is not the slow part. Measured with the
same suraes publisher (2,000,000 messages of 16 bytes, QoS 0), on this machine:

| Broker | pub-q0-small |
|---|---:|
| rumqttd 0.20 (Rust, multi-threaded) | 2.2 M/s |
| Mosquitto 2.1.4 (C, one thread) | 0.6 M/s |
| NanoMQ 0.24 (C, built from source) | 0.1 M/s |

So the runs use **rumqttd**, with the settings of [rumqttd.toml](rumqttd.toml) (v4 on port 18836, v5
on 18837). It connects 1,000 clients slowly (the `conns` row takes 5 s for every client; the same
rows against Mosquitto, which accepts them in a fifth of a second, are in RESULTS.md).

## Running

```sh
cargo install rumqttd --root /tmp/rq                # the broker
export BROKER_CMD="/tmp/rq/bin/rumqttd -c bench/rumqttd.toml"
(cd suraes && suraes build)                          # build/mqttbench
(cd rust && cargo build --release)                   # rumqttc
(cd go && go build -o bin/mqttbench .)               # paho.mqtt.golang (and eclipse/paho.golang for MQTT_VERSION=5)
(cd node && npm install)                             # mqtt.js
(cd python && python3 -m venv venv && ./venv/bin/pip install paho-mqtt)
python3 run.py                       # ROUNDS=3, ONLY=suraes,rumqttc, WORKLOADS=pub-q0-small,rtt-q0, MQTT_VERSION=5
python3 report.py results.json       # the tables of RESULTS.md
python3 report.py results.json --readme   # and into ../README.md
```

`run.py` takes `BENCH_LOCK` (a directory made with `mkdir`; it waits while it exists) for each
workload, so that benchmarks on one machine do not disturb each other. The CPU column is user +
system time of the whole process divided by the messages, which includes starting the program;
the broker's CPU is not in it.
