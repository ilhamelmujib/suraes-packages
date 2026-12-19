# Results

Median of 5 runs; Kafka 3.9, one node in docker; macOS, Apple silicon, 10 cores. See README.md for settings.

### startup: connect, one metadata call, close

| client | ms | RSS MB |
|---|---:|---:|
| suraes | 5 | 2 |
| franz-go | 3 | 13 |
| librdkafka | 75 | 16 |

### prod-small-a1: produce 2,000,000 x 16 B, acks=1

| client | records/s | MB/s | CPU s per 1M records | RSS MB | rounds (records/s) |
|---|---:|---:|---:|---:|---|
| suraes | 7067513 | 113.1 | 0.2 | 6 | 6925276, 7165861, 7142882, 6509973, 7067513 |
| franz-go | 6786102 | 108.6 | 0.3 | 52 | 6764870, 6883592, 6665356, 6786102, 6807097 |
| librdkafka | 3479865 | 55.7 | 0.7 | 158 | 3479865, 3523304, 3463173, 3330697, 3535512 |

### prod-small-all: produce 2,000,000 x 16 B, acks=all, idempotent

| client | records/s | MB/s | CPU s per 1M records | RSS MB | rounds (records/s) |
|---|---:|---:|---:|---:|---|
| suraes | 6932241 | 110.9 | 0.2 | 6 | 7258264, 7100151, 6932241, 6697967, 6700011 |
| franz-go | 6789373 | 108.6 | 0.3 | 43 | 6870609, 6657346, 6793571, 6197265, 6789373 |
| librdkafka | 3452222 | 55.2 | 0.8 | 128 | 3449858, 3461405, 3399672, 3452955, 3452222 |

### prod-1k-a1: produce 300,000 x 1 KiB, acks=1

| client | records/s | MB/s | CPU s per 1M records | RSS MB | rounds (records/s) |
|---|---:|---:|---:|---:|---|
| suraes | 597072 | 611.4 | 1.4 | 75 | 548793, 602970, 566363, 653521, 597072 |
| franz-go | 608175 | 622.8 | 0.8 | 47 | 569514, 576625, 608175, 672380, 662060 |
| librdkafka | 603935 | 618.4 | 2.4 | 162 | 563769, 603935, 499248, 698913, 714667 |

### prod-1k-all: produce 300,000 x 1 KiB, acks=all, idempotent

| client | records/s | MB/s | CPU s per 1M records | RSS MB | rounds (records/s) |
|---|---:|---:|---:|---:|---|
| suraes | 644971 | 660.5 | 1.4 | 75 | 620583, 667152, 644971, 694210, 539573 |
| franz-go | 679016 | 695.3 | 0.7 | 48 | 679016, 639231, 685500, 673588, 703746 |
| librdkafka | 562112 | 575.6 | 2.7 | 157 | 548996, 618914, 562112, 492250, 597664 |

### consume-small: consume 2,000,000 x 16 B

| client | records/s | MB/s | CPU s per 1M records | RSS MB | rounds (records/s) |
|---|---:|---:|---:|---:|---|
| suraes | 11211404 | 179.4 | 0.3 | 67 | 10484318, 11294199, 11044792, 11211404, 11238486 |
| franz-go | 18861163 | 301.8 | 0.4 | 74 | 20220402, 13681201, 18390974, 18861163, 19197727 |
| librdkafka | 134078 | 2.1 | 1.5 | 224 | 125739, 143640, 125745, 143814, 134078 |

### consume-1k: consume 300,000 x 1 KiB

| client | records/s | MB/s | CPU s per 1M records | RSS MB | rounds (records/s) |
|---|---:|---:|---:|---:|---|
| suraes | 1231203 | 1260.8 | 2.5 | 88 | 1255319, 1231203, 1228793, 1242472, 1196316 |
| franz-go | 1472949 | 1508.3 | 1.3 | 55 | 1537145, 1472949, 1444509, 1504280, 1454997 |
| librdkafka | 411138 | 421.0 | 3.3 | 176 | 409030, 404895, 411138, 412032, 411475 |

### latency: latency

| client | p50 (us) | p99 (us) | CPU s | RSS MB |
|---|---:|---:|---:|---:|
| suraes | 183 | 246 | 0.3 | 4 |
| franz-go | 208 | 281 | 0.6 | 20 |
| librdkafka | 193 | 400 | 0.4 | 39 |

The CPU column includes starting the process and, for consume, filling the topic.
