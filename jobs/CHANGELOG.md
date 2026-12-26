# Changelog

## 0.1.1

- Runs on suraes 0.7 too.

## 0.1.0

First release. Needs suraes 0.6 and the `postgres` package.

- **Jobs in PostgreSQL**: one table (`suraes_jobs`), made by `q.migrate()` or by your own
  migration from `schema.schemaSql()`. A job has a kind, JSON arguments, a queue, a priority,
  a time to run, a number of attempts, tags and metadata.
- **Inserting**: `insert`, `insertValue` (a `@derive(Json)` value), `insertMany` (one
  statement for a batch), and `insertTx` / `insertManyTx` inside your own transaction (the
  outbox pattern: the job exists exactly when the transaction commits). Delays and times,
  priorities, and unique keys: a second job with the key of one that has not finished is not
  inserted, and the insert gives the id of the first.
- **Working**: `jobs.start(q, workers, queues=[name: size])` runs a runner. Workers take due
  jobs with `FOR UPDATE SKIP LOCKED`, so no two take the same job. A finished batch is
  written and the next one taken in one statement. LISTEN/NOTIFY wakes an idle runner (one
  insert of a process announces at a time, so concurrent inserts do not wait for each
  other's NOTIFY); otherwise it polls. `stop()` lets the running jobs finish. `runAvailable`
  works the due jobs in the calling task (for tests).
- **Outcomes**: `ok` completes a job; `err` retries it after attempt⁴ seconds (±10%) until its
  attempts run out, then discards it; a panic counts as an error. `addOutcome` workers can
  also snooze (the attempt does not count), cancel or discard. Every error is kept with the
  job.
- **Upkeep**, done by one runner at a time (an advisory lock): jobs still running after
  `rescueAfter` (an hour) are put back, completed jobs are deleted after a day and failed ones
  after a week, and periodic jobs are inserted: every so many seconds or on a cron schedule
  (UTC), once per time however many runners there are.
- **Looking after the queue**: `get`, `list`, `counts`, `cancel`, `retry`, `delete`.

Not in 0.1: job timeouts (a hung job is put back after `rescueAfter`), pausing a queue,
workflows and dependencies between jobs, a web UI, time zones in cron schedules.
