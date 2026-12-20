# jobs

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/jobs-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-PostgreSQL-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Background jobs in PostgreSQL.** Your program inserts a job (an email to send, a report to
build) and returns at once. A runner, in the same process or another, works it: with
retries and backoff, delays and priorities, unique jobs, periodic jobs, and a job inserted
inside your own transaction that exists only if that transaction commits. There is no
broker to run: the queue is a table in the database you already have, on the
[`postgres`](../postgres/) package.

## Benchmarks

The same workloads in suraes, in [River](https://riverqueue.com) 0.51 (Go, pgx) and in
[apalis-postgres](https://github.com/geofmureithi/apalis) 1.3 (Rust, sqlx, tokio), against one
PostgreSQL 18 in Docker on the same machine (Apple M5, macOS, loopback, best of 3 runs, each
client in a process of its own). Each client runs its library's recommended settings with
100 workers. [bench/](bench/) has the programs and how to run them;
[bench/RESULTS.md](bench/RESULTS.md) has every table.

| Workload | suraes jobs | River (Go) | apalis-postgres (Rust) |
|---|---:|---:|---:|
| insert one job at a time (jobs/s) | **3,863** | 1,283 | 1,116 |
| insert one job at a time from 16 tasks (jobs/s) | **15,736** | 7,325 | 3,530 |
| insert 100,000 jobs in batches of 1,000 (jobs/s) | **188,178** | 114,062 | 98,710 |
| work 50,000 waiting jobs, 100 at a time (jobs/s) | **49,699** | 42,083 | 6,771 |
| 4 tasks insert 40,000 jobs while 100 workers work them (jobs/s) | **4,964** | 2,967 | 2,132 |
| insert to start on an idle runner, p50 (µs, lower is better) | **694** | 2,188 | 2,832 |
| insert to start on an idle runner, p99 (µs, lower is better) | **2,335** | 28,416 | 7,306 |
| client CPU per job, work (µs, lower is better) | **7.8** | 21.6 | 17.4 |
| peak memory, work (MB) | 22 | 39 | **11** |

Where it is behind: apalis-postgres uses half the memory, 10–11 MB against 22–24 MB while
working jobs, and 10 MB against 38 MB when 16 tasks insert at once (River: 25 MB). For bulk
inserts apalis spends 0.5 µs of client CPU per job against 1.1 µs here, though it inserts
half as many jobs per second. suraes is ahead on every throughput and latency row, and in
client CPU on every other workload.

Why: one statement writes a finished batch and takes the next, where River and apalis
complete and fetch in separate statements. And a process announces new jobs (`pg_notify`)
from one insert at a time, since Postgres makes transactions that notify commit one after
another; the inserts that overlap it get one announcement after them. River instead limits
how often it notifies and polls in between, which is where its p99 comes from.

## Install

```sh
suraes add jobs                    # or jobs@0.1.0
```

jobs 0.1 needs suraes 0.6 and PostgreSQL 12 or newer.

## Quick start

```suraes
import pkg.jobs
import pkg.jobs.workers.{Workers}

@derive(Json)
struct Welcome {
    email: String
}

fun main() -> Result[(), Error] {
    let q = jobs.connect("postgres://app:secret@127.0.0.1:5432/app")?
    q.migrate()?                                       // makes the table, once

    // anywhere in your program
    let _ = q.insertValue("email.welcome", Welcome(email="ana@example.com"))?

    // the worker process
    var w = Workers()
    w.addTyped[Welcome]("email.welcome", { args, job ->
        sendWelcome(args.email)?                       // err(...) runs it again later
        ok(())
    })
    let r = jobs.start(q, w, queues=["default": 20])?  // 20 jobs at once
    // ... until the program should end
    let _ = r.stop()                                   // lets running jobs finish
    ok(())
}
```

[examples/](examples/) has a worker process, every kind of insert, the outbox pattern,
periodic jobs, looking after the queue, and testing with `runAvailable`.

## What it does

| | |
|---|---|
| Connect | `jobs.connect(url, poolSize=)`; `jobs.withPool(pool)` to share a `postgres.Pool`; `q.migrate()`, or `schema.schemaSql()` for your own migrations; `q.db()` the pool; `q.close()` |
| Insert | `q.insert(kind, argsJson, opts)`, `q.insertValue(kind, value, opts)`, `q.insertMany([NewJob])`, and `q.insertTx(c, …)` / `q.insertManyTx(c, …)` inside your transaction → `Inserted` (`id`, `duplicate`) |
| Options | `InsertOpts(queue=, priority=, maxAttempts=, delay=, at=, uniqueKey=, tags=, meta=)` |
| Work | `Workers`: `add(kind, { job -> … })`, `addTyped[A](kind, { args, job -> … })`, `addOutcome(kind, …)` → `Outcome.done` / `.snooze(seconds)` / `.cancel(why)` / `.discard(why)`; `jobs.start(q, workers, queues=, opts=, periodic=)` → `Runner` (`stop`, `waitIdle`, `count`, `busy`, `error`); `runAvailable(q, workers, queue=)` |
| A job | `Job`: `id`, `kind`, `queue`, `args`, `argsAs[T]()`, `attempt`, `maxAttempts`, `lastAttempt()`, `priority`, `createdAt` |
| Periodic | `Periodic(name=, kind=, args=, every=, cron=, opts=, runOnStart=)`; cron in UTC: `0 3 * * *`, `*/15 9-17 * * 1-5`, `@daily` |
| Look after | `q.get(id)`, `q.list(state=, queue=, kind=, limit=, beforeId=)`, `q.counts()`, `q.cancel(id)`, `q.retry(id)`, `q.delete(id)` |
| Runner options | `Options(pollInterval=, listen=, rescueAfter=, keepCompleted=, keepFailed=, maintenanceInterval=, maintenance=, name=)` |
| Errors | `JobsError`: `.db(PgError)`, `.invalid(String)` |

## Guides

### How a job runs

A job is a row of `suraes_jobs` and moves through these states:

```
available ──► running ──► completed
    ▲            │  └───► retryable ──► running again
    └── snooze ──┘  └───► discarded (out of attempts) / cancelled
```

A job is due when its `scheduled_at` has come. Each queue of a runner has a producer task
with a connection of its own. The producer takes as many due jobs as its queue has idle
workers (`FOR UPDATE SKIP LOCKED`, so two runners never take the same job) and hands them to
worker tasks. It writes what became of the finished jobs in the same statement that takes
the next ones: a busy queue costs one round trip per batch, and batches grow with the load
by themselves.

An idle runner hears of a new job through LISTEN/NOTIFY and starts it within a round trip.
It also looks every `pollInterval` (1 s), which is how scheduled jobs and retries are found.
Postgres commits one transaction that notifies at a time, so within a process one insert at
a time announces. The inserts that overlap it leave the announcement to it, and it sends one
more after they have committed.

### Failures, retries, outcomes

`err(e)` fails the attempt. The job runs again after attempt⁴ seconds, give or take 10% (1 s,
16 s, 81 s, …), until `maxAttempts` (25) is used up; then it is `discarded`. A panic in the
worker fails the attempt the same way, and so does a kind with no worker (a newer deployment
may have it). Each error is added to the job's `errors` with its time and attempt.

A worker added with `addOutcome` can also return `Outcome.snooze(seconds)` (run again later;
the attempt does not count), `.cancel(why)` or `.discard(why)`. `addTyped` discards a job
whose arguments do not fit the type, since running it again would not help.

### Inside your transaction

```suraes
q.db().transaction { c ->
    let order = (c.queryRow("INSERT INTO orders (total) VALUES ($1) RETURNING id", [Value.int(total)])?).intAt(0)?
    let _ = q.insertTx(c, "email.receipt", "{{\"order\": {order}}}").mapErr { e -> PgError.decode(e.message()) }?
    ok(order)
}?
```

The job is in the table if and only if the transaction commits, so no receipt goes out for
an order that was rolled back, and no order is left without its receipt. Runners hear of the
job at the commit.

### Unique jobs

With `uniqueKey`, a second insert of the same key, made while the first job waits, runs or
waits for a retry, does not insert anything: it returns the first job's id with
`duplicate=true`. Once that job has finished, the key is free again. To have at most one
job per period, put the period in the key: `uniqueKey="report:{day}"`.

### Periodic jobs

Pass `periodic=[Periodic(…)]` to `start`. The runner that holds the upkeep lock inserts each
periodic job when its time comes (its next time is kept in `suraes_jobs_periodic`), so it is
inserted once per time however many runners there are. Cron schedules have five fields and
are in UTC.

### Upkeep

One runner at a time (a `pg_try_advisory_xact_lock`) does the upkeep. A job still `running`
after `rescueAfter` (an hour), because its runner died or it hangs, is put back as retryable.
Completed jobs are deleted after `keepCompleted` (a day; 0 deletes them as they complete) and
cancelled and discarded ones after `keepFailed` (a week). Periodic jobs are inserted here
too.

### Connections

Each queue's producer borrows a connection of the pool for each round (one statement
finishes a batch and takes the next) and gives it back while the queue waits; the upkeep
borrows one now and then. The listener keeps a connection of its own, outside the pool,
opened with the pool's settings (`pool.connect()`), since a LISTEN stays with its connection.
Size the pool (`poolSize`, 20 by default) for one connection per busy queue plus your own
inserts.

### Testing

`runAvailable(q, workers, queue=)` works the due jobs of a queue in the calling task, one
after another, and returns how many it ran. It needs no runner, so a test can insert, run,
then look at the result.

## Tests

`suraes test` runs the cron tests on their own. With `PG_URL` set
(`postgres://user:pass@host:5432/db`) it also runs the queue tests against that server; they
drop and remake the tables.
