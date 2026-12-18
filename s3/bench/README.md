# Benchmarks

The same workloads with each client against one S3 server on the same machine. `run.py`
starts every (client, workload) as a process of its own under `/usr/bin/time -l`, takes
the best of several runs, and writes `results.json` and `RESULTS.md`.

| Workload | What it does |
|---|---|
| startup | process start to the first `PUT` and `GET` answered |
| put1, get1 | 2,000 `PUT` / `GET` of a 4 KB object, one task, one after the other |
| put32, get32 | 32 tasks, 250 `PUT` / `GET` each (8,000 in all) |
| upload | a 100 MB file as a multipart upload (16 MiB parts, 8 at a time) |
| download | the same 100 MB object into a file (16 MiB ranges, 8 at a time, where the client has them) |
| list | 10 × `ListObjectsV2` of 2,000 keys (two pages), every key read |

## Running

```sh
# a MinIO on 127.0.0.1:19000 (the minio binary, or `docker run -p 19000:9000 minio/minio server /data`)
export S3_ENDPOINT=http://127.0.0.1:19000 S3_ACCESS_KEY=… S3_SECRET_KEY=…
(cd suraes && suraes build)                       # the s3 package
(cd go && go build -o ../gobench .)               # aws-sdk-go-v2 and minio-go
(cd rust && cargo build --release)                # aws-sdk-s3
python3 run.py [--runs 5] [client] [workload]    
```

Each client has the settings that suit it best: connection reuse for as many as the
tasks, a checksum only where the protocol needs one (`RequestChecksumCalculation` is
`WhenRequired`), parts of 16 MiB with 8 at a time (`BENCH_CONC`). The suraes client sends
`UNSIGNED-PAYLOAD`; the Go and Rust SDKs hash the body of a `PUT` over plain HTTP
because they must. Over TLS, all of them leave the body unsigned.
The results are in the package's README and in [RESULTS.md](RESULTS.md).
