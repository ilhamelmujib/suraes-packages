# Benchmarks

The same workloads with each queue against one PostgreSQL 18 (in Docker, on the same
machine). `run.py` runs every (client, workload) as a process of its own under
`/usr/bin/time -l`, takes the best of several runs, and writes `results.json` and
`RESULTS.md`. Each program empties its own table first. The jobs do nothing, so what is
measured is the queue: its SQL, its round trips and its own CPU.

| Workload | What it does |
|---|---|
| insert1 | 5,000 jobs inserted one at a time, each its own transaction; jobs/s, p50 and p99 of an insert |
| insert16 | 16 tasks insert 1,000 jobs each, one at a time, at once |
| insertMany | 100,000 jobs in batches of 1,000 (each queue's bulk insert) |
| work | 50,000 waiting jobs, worked by 100 workers of one queue: from the start of the runner to its stop, with every job written back |
| latency | an idle runner; 300 jobs inserted one after another, each when the one before has started: the time from the insert to the start of the job |
| mixed | 4 tasks insert 40,000 jobs one at a time while 100 workers work them, until the last is done |

Every program checks its table afterwards (how many jobs are there, or completed);
`run.py` warns when two clients disagree.

The clients:

- **River** (Go, github.com/riverqueue/river): the configuration of its own `river bench`
  (`FetchCooldown` 2 ms, `FetchPollInterval` 20 ms), 100 workers, `InsertMany` for the bulk
  insert and `InsertManyFast` to fill the table for `work`.
- **apalis-postgres** (Rust): `batch_size(100)`, `with_pubsub()` (LISTEN/NOTIFY), a
  concurrency of 100 on tokio.
- **suraes jobs**: the defaults (poll every second, LISTEN on), 100 workers.

## Running

```sh
docker run -d --name suraes-jobs -e POSTGRES_PASSWORD=jobs -e POSTGRES_DB=jobs \
    -p 127.0.0.1:15499:5432 postgres:18 -c max_connections=300
(cd suraes && suraes build)                    # the jobs package
(cd go && go build -o gobench .)               # River
(cd rust && cargo build --release)             # apalis-postgres
PG_URL=postgres://postgres:jobs@127.0.0.1:15499/jobs python3 run.py [--runs 3] [client] [workload]
```
