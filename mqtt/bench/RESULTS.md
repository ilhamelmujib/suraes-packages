# Results

suraes 0.4.0-dev, rumqttc 0.24, paho.mqtt.golang 1.5.2, mqtt.js 5.18.0 and paho-mqtt 2.2.0,
MQTT 3.1.1, against rumqttd 0.20 with [rumqttd.toml](rumqttd.toml), on one machine (Apple M5,
macOS, loopback). Each client and workload is a process of its own, run 3 times; the tables
show the median. [README.md](README.md) says what each workload does.

paho.mqtt.golang did not finish `pubsub-q1-small` or `pubsub-q1-1k` in any round (no result
within 150 s, killed), so those cells are empty.

## Throughput (messages per second, higher is better; median of the rounds)

| Workload | suraes | rumqttc | paho.mqtt.golang | mqtt.js | paho-mqtt |
|---|---:|---:|---:|---:|---:|
| pub-q0-small | **2,438,320** | 799,748 | 108,015 | 1,054,015 | 149,399 |
| pub-q0-1k | **1,710,009** | 709,270 | 103,682 | 974,207 | 152,467 |
| pub-q1-small | **1,687,210** | 633,909 | 83,365 | 258,576 | 21,102 |
| pub-q1-1k | **1,782,277** | 557,902 | 82,213 | 240,642 | 21,057 |
| pub-q2-small | **1,493,908** | 599,813 | 6,347 | 136,792 | 18,035 |
| pub-q2-1k | **1,369,958** | 503,849 | 45,055 | 135,590 | 17,587 |
| pubsub-q0-small | **1,299,143** | 1,275,762 | 86,381 | 585,768 | 56,311 |
| pubsub-q0-1k | **1,019,831** | 867,464 | 80,684 | 511,916 | 52,738 |
| pubsub-q1-small | 797,133 | **838,513** |  | 223,102 | 15,382 |
| pubsub-q1-1k | 679,509 | **691,887** |  | 188,238 | 15,731 |

## Round trip: publish, and wait for the message to come back (microseconds, lower is better)

| Client | QoS | p50 | p99 | mean |
|---|---|---:|---:|---:|
| suraes | 0 | 35.0 | **45.1** | 35.1 |
| rumqttc | 0 | 37.3 | 54.7 | 37.4 |
| paho.mqtt.golang | 0 | 41.8 | 57.6 | 42.6 |
| mqtt.js | 0 | **31.5** | 46.7 | **32.1** |
| paho-mqtt | 0 | 52.8 | 75.6 | 53.9 |
| suraes | 1 | **38.1** | **52.2** | **38.1** |
| rumqttc | 1 | 39.5 | 56.0 | 39.8 |
| paho.mqtt.golang | 1 | 57.5 | 93.5 | 59.2 |
| mqtt.js | 1 | 40.2 | 61.0 | 41.0 |
| paho-mqtt | 1 | 78.3 | 106.9 | 78.4 |

## CPU per message (microseconds of user + system time per message, lower is better)

| Workload | suraes | rumqttc | paho.mqtt.golang | mqtt.js | paho-mqtt |
|---|---:|---:|---:|---:|---:|
| pub-q0-small | **0.07** | 2.16 | 18.27 | 1.04 | 8.20 |
| pub-q0-1k | **0.34** | 2.40 | 19.28 | 1.24 | 8.60 |
| pub-q1-small | **0.28** | 2.90 | 33.10 | 4.50 | 49.40 |
| pub-q1-1k | **0.60** | 3.15 | 33.50 | 5.35 | 51.00 |
| pub-q2-small | **0.25** | 3.00 | 186.15 | 8.30 | 59.00 |
| pub-q2-1k | **0.60** | 3.40 | 60.00 | 9.30 | 62.00 |
| pubsub-q0-small | **0.50** | 1.22 | 36.12 | 2.02 | 26.00 |
| pubsub-q0-1k | **1.15** | 1.70 | 39.40 | 2.70 | 29.00 |
| pubsub-q1-small | **0.83** | 2.03 |  | 5.40 | 72.67 |
| pubsub-q1-1k | **1.20** | 2.30 |  | 7.50 | 74.00 |
| rtt-q0 | 21.00 | 22.50 | 38.00 | **20.50** | 36.00 |
| rtt-q1 | 26.50 | **26.00** | 77.50 | 27.50 | 64.00 |

## Peak memory (MB, lower is better)

| Workload | suraes | rumqttc | paho.mqtt.golang | mqtt.js | paho-mqtt |
|---|---:|---:|---:|---:|---:|
| pub-q0-small | **4.7** | 8.4 | 672.8 | 245.1 | 402.7 |
| pub-q1-1k | 19.3 | **18.2** | 86.3 | 279.1 | 67.5 |
| pubsub-q0-1k | 21.7 | **17.9** | 20.5 | 114.4 | 78.5 |
| rtt-q0 | **6.7** | 7.1 | 18.1 | 108.1 | 29.1 |
| conns | 84.8 | 290.9 | **76.7** | 138.4 | 116.7 |

## Startup and many connections (lower is better)

| | suraes | rumqttc | paho.mqtt.golang | mqtt.js | paho-mqtt |
|---|---:|---:|---:|---:|---:|
| connect + first QoS 1 publish acknowledged (ms) | 0.84 | **0.28** | 0.45 | 20.44 | 1.86 |
| whole process, start to exit (ms) | 6 | **6** | 6 | 60 | 55 |
| 1,000 connections: time to connect them all (ms) | 5924 | **5006** | 5929 | 5952 | 120123 |
| 1,000 connections: peak memory (MB) | 85 | 291 | **77** | 138 | 117 |
| 1,000 connections: CPU time (s) | 0.51 | **0.16** | 0.51 | 0.39 | 5.17 |

