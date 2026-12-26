# lease

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/lease-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-Redis%20or%20PostgreSQL-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**One at a time, over all servers:** a lock, a number of seats, or a leader, in
[Redis](../redis/), [PostgreSQL](../postgres/) or memory. A holder that dies is followed by the
next, and one that lost its lease knows it.

```sh
suraes add lease            # or lease@0.1.0
```

Needs suraes 0.7, and for several servers Redis 5 or PostgreSQL 11 or later (checked with
Redis 8 and PostgreSQL 17).

## Quick start

```suraes
import pkg.lease
import pkg.lease.inredis
import pkg.redis

let pool = redis.pool("127.0.0.1:6379", timeout=2.0, waitTimeout=2.0)?
let leases = lease.leases(inredis.store(pool))

// one server writes the report; the others wait up to 30 seconds for their turn
leases.run("report:2026-12", wait=30.0) { held ->
    writeReport(token=held.token)
}?

// at most 3 calls at the same time, from all servers together
let answer = leases.run("model-api", seats=3) { _ -> ask(question) }?

// one server does this, and another goes on when it dies
leases.lead("cron") { held ->
    while held.isHeld() {
        runWhatIsDue()
        time.sleep(1.0)
    }
}
```

In PostgreSQL only the store is another:

```suraes
import pkg.lease.inpostgres
import pkg.postgres

let leases = lease.leases(inpostgres.store(postgres.poolUrl(url, timeout=2.0)?)?)
```

## What it does

| | |
|---|---|
| `lease.leases(store, ttl=)` | leases in a store; `ttl` (15 seconds) after a server died, what it held is free again |
| `tryHold(name, seats=)` | the lease if it is free now, else `nil` |
| `hold(name, seats=, wait=)` | waits for it, in the order in which they came over all servers |
| `run(name, seats=, wait=) { held -> … }` | holds it while the block runs |
| `lead(name) { held -> … }` | runs the block on one server at a time, and waits for its turn again when it lost the lease |
| `count(name)` | how many hold it now |
| `held.token`, `isHeld()`, `check()`, `waitLost(timeout)`, `release()` | what a holder has |
| `lease.memory()`, `inredis.store(pool)`, `inpostgres.store(pool)` | the stores; your own is a `lease.Store` |

A lease that is held is renewed in the background, three times in its length, until it is
given back, the value is dropped, or the task that holds it is cancelled.

## What a lease can promise

A server can stand still at any moment (a machine that sleeps, a network that hangs), and go
on after its lease has ended. No lock with an end can prevent that; Martin Kleppmann explains
it in [How to do distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html).
What this package does about it:

- **The holder knows first.** It counts its time from before it asked, on a clock that nobody
  can set, and trusts only 90% of it. After that `isHeld()` is false, `check()?` stops the work
  between two steps, `run` answers an error, and `lead` cancels its block at the next wait.
- **Tokens rise.** Everyone who gets a name has a higher `held.token` than all before. When the
  work must not be done twice, send it along and let the place you write to refuse a lower one:

  ```sql
  UPDATE report SET body = $1, token = $2 WHERE id = $3 AND token <= $2
  ```

- **Where Redis is weaker.** A Redis that restarts without its last writes, or a replica that
  takes over, has forgotten leases that are still held, and two may hold one for a while. The
  token rises also then, as long as its clock is not set back. PostgreSQL loses nothing it
  confirmed (unless `synchronous_commit` is off); choose it when that matters more than speed.

While the store is away nothing is lost at once: renewing is tried again until the lease ends.

## Good to know

- **Who waits asks again**, after 10 milliseconds at first and 250 at most, so a lease that
  was given back is taken up to a quarter of a second later. For many short pieces of work
  that adds up; [jobs](../jobs/) is made for those.
- A server that stops in good order should give back what it holds: cancel the task that
  leads. One that is simply ended is followed after `ttl`.
- On x86-64, suraes 0.7 does not free yet what a cancelled task held in memory. The lease
  itself is given back there too, but a server that leads and loses it often should be
  started again now and then.
- Everyone who uses a name must give the same `seats`.
- Set a `timeout` on the pool well below a third of `ttl`, or a store that hangs takes the time
  in which a lease is renewed.
- PostgreSQL gets the tables `lease_held` and `lease_line`, two sequences and a function at the
  start (another name with `table=`), so the user of the database must be allowed to make them.
  No lock of a session is used, only one that ends with its transaction.

## Checked

The same tests for all three stores: twelve tasks for one seat and for three (never more, and
all get their turn), eight that ask at the same moment, the order of the line, holders that
die, tasks cancelled while they hold and while they wait, and a leader that is followed. In
memory also a store that goes away and one that forgets everything. By hand: a leading process
ended with `kill -9`, followed by another.

```sh
suraes test                              # in memory
REDIS_ADDR=127.0.0.1:6379 PG_URL=postgres://app@localhost/app suraes test
```

**Not done:** speed has not been measured against other libraries yet; a pooler such as
PgBouncer, Redis Cluster and a Redis that fails over have not been tried; locks that many
readers share; being told at once when a lease is free.
