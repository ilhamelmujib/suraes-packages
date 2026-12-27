# Benchmarks

The same workloads with each implementation, in one thread, on one machine. `gen.py`
writes the inputs to `data/` (the same bytes every time) and compresses the four large
ones with `zstd -3`: those frames are what every decoder reads. Each program times every
workload itself (the best of the runs that fit in a second, at least three) with buffers
it keeps between runs; `run.py` runs each program several times, keeps the best time of
each workload, checks that every decoder gave the same bytes, and writes `results.json`
and `RESULTS.md`.

| Input | What it is |
|---|---|
| log.txt | 10 MB of log lines |
| rows.json | 10 MB of JSON objects, one a line |
| code.txt | the Suraes source of this repository, about 9 MB |
| nums.bin | 8 MB of 64-bit numbers that grow, with noise in their low bits |
| msgs.json | 20,000 JSON objects of about 190 bytes: each is compressed to a frame of its own, with a new output buffer each, and read back |

The implementations:

- **Suraes zstd**: `Compressor(level: 1 | 3)`, `Decompressor()`.
- **libzstd 1.6.0** (C) through Rust's `zstd` crate 0.13.6: `bulk::Compressor::new(1 | 3)`,
  `bulk::Decompressor`.
- **klauspost/compress 1.21.0** (Go): `SpeedFastest` for level 1 and `SpeedDefault` for
  level 3, one goroutine, no checksum; `DecodeAll`.
- **ruzstd 0.8.3** (Rust, no C): `compress_to_vec` with `Fastest`, its only level that
  compresses; `StreamingDecoder`.

## Running

```sh
python3 gen.py                                 # needs the zstd program
(cd suraes && suraes build)
(cd go && go build -o gobench .)
(cd rust && cargo build --release)
python3 run.py [--runs 5]
```
