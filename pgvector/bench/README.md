# Benchmarks

The same workloads with each client against one PostgreSQL 18 with pgvector 1.0 (in
Docker, on the same machine). `run.py` first makes the tables (`pgvbench setup`: the rows
to read and to search are made by the server, so every client reads the same ones), then
runs every (client, workload) as a process of its own under `/usr/bin/time -l`, takes the
best of several runs, and writes `results.json` and `RESULTS.md`.

| Workload | What it does |
|---|---|
| insert1 | 5,000 rows with a 1536-dimension vector (OpenAI's `text-embedding-3-small`), inserted one at a time; rows/s, p50 and p99 of an insert |
| insert16 | 16 tasks insert 500 such rows each, one at a time, at once (a pool of 16) |
| copy | 50,000 rows of 768 dimensions with `COPY … FROM STDIN (FORMAT BINARY)` |
| read | 50,000 rows of 768 dimensions read and decoded, streamed (the statement prepared by a first run, the second timed) |
| knn | 2,000 searches for the 10 nearest of 100,000 vectors of 128 dimensions (HNSW, cosine distance, `ef_search` 40), one at a time |
| knn16 | 16 tasks make 250 such searches each, at once |
| encode | a 1536-dimension vector into pgvector's binary form, 20,000 times: no server |
| decode | the same back, 20,000 times: no server |

The vectors a client sends come from one generator (a 64-bit LCG) in every language. Each
program checks what it read (the sum of the first number of each vector read, rounded, and
the dimensions; the rows found); `run.py` warns when two clients disagree.

The clients, each in pgvector's binary form both ways:

- **pgvector-go** 0.4.1 with **pgx** v5.13 (Go): `pgxvec.RegisterTypes` on each
  connection, `pgxpool` for the 16 tasks, `CopyFrom` for COPY.
- **pgvector-rust** 0.4.2 with **tokio-postgres** 0.7.19 (Rust, tokio 1.54): prepared statements, a
  connection per task, `BinaryCopyInWriter` for COPY, `query_raw` to stream the read.
- **suraes pgvector**: `pgvector.register` (`registerClient` on a connection), a pool of
  16 for the 16 tasks, `copyRows` with `pgvector.write`, `queryEach` to stream the read.

## Running

```sh
docker run -d --name pgvector --shm-size=2g -e POSTGRES_PASSWORD=vec -e POSTGRES_DB=vec \
  -p 127.0.0.1:15500:5432 pgvector/pgvector:pg18 -c max_connections=200 \
  -c shared_buffers=1GB -c maintenance_work_mem=1GB
(cd suraes && suraes build)
(cd go && go build -o gobench .)
(cd rust && cargo build --release)
PG_URL=postgres://postgres:vec@127.0.0.1:15500/vec python3 run.py --runs 3
```

`--shm-size` gives the parallel HNSW build of the setup room (Docker's default 64 MB is
too little). `--no-setup` keeps the tables of an earlier run.
