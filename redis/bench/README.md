# Benchmarks

The same workloads in each language, against one Redis server (`REDIS_ADDR`, default
`127.0.0.1:6379`). Each prints one line per workload: its name and the best of 5 runs in
milliseconds.

| Workload | What it does |
|---|---|
| set | 20,000 `SET` of a 16-byte value, one round trip each |
| get | 20,000 `GET`, one round trip each |
| mget | 200 × `MGET` of 1,000 keys (32-byte values), read as text |
| pipeline | 10 × 10,000 `INCR` in one round trip |
| big | 200 × `GET` of a 1 MB value, as bytes |
| hgetall | 2,000 × `HGETALL` of a 100-field hash, into a map |
| lrange | 1,000 × `LRANGE 0 -1` of a 1,000-value list |

## Running

```sh
export REDIS_ADDR=127.0.0.1:6379
(cd suraes && suraes build && ./build/redisbench)
(cd go && go run .)                                   # go-redis v9, one connection
(cd rust && cargo run --release)                      # redis-rs, a sync connection
cc -O2 c/main.c -lhiredis -o hiredisbench && ./hiredisbench
(cd node && npm install && node main.js)              # ioredis
pip install redis hiredis && python3 python/main.py   # redis-py with hiredis
```

Each client uses one connection and protocol 2 (RESP2), and turns replies into the
values a program would use (text, a map, a list), as the suraes client does. The
results are in the package's README.
