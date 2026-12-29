-- Jobs: work done after the request, by the worker (src/worker.sur). `enqueue` runs in the transaction of the
-- change the job is about (the outbox pattern); the rest runs as the owner of the tables, across tenants.

-- Adds a job to run in `delay` seconds, in the transaction. The payload is JSON.
-- enqueue(tenant, kind, payload, delay)
insert into jobs (tenant_id, kind, payload, run_at) values (:tenant, :kind, :payload, now() + make_interval(secs => :delay::int8))

-- Takes up to `most` due jobs for `lease` seconds: no other worker takes them until the lease ends (when this
-- worker has died, say). `attempts` includes this one.
-- claim(most, lease) -> many Job
update jobs set locked_until = now() + make_interval(secs => :lease::int8), attempts = attempts + 1
where id in (
    select id from jobs
    where done_at is null and failed_at is null and run_at <= now() and (locked_until is null or locked_until < now())
    order by run_at, id
    limit :most
    for update skip locked)
returning id, tenant_id as tenant, kind, payload, attempts

-- done(id)
update jobs set done_at = now(), locked_until = null where id = :id

-- The job failed: it runs again in `retryIn` seconds, or never when `isLast`.
-- failed(id, error, retryIn, isLast)
update jobs set locked_until = null, last_error = :error, run_at = now() + make_interval(secs => :retryIn::int8),
    failed_at = case when :isLast then now() end
where id = :id

-- For /api/health and the tests.
-- counts() -> one Counts
select count(*) filter (where done_at is null and failed_at is null) as "waiting!",
    count(*) filter (where failed_at is not null) as "failed!"
from jobs
