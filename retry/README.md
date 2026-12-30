# retry

What failed is tried again: after pauses that grow, within a time, and not at all while a service is down.

```sh
suraes add retry                # writes retry = "0.1" in suraes.toml
```

```suraes
import pkg.retry.{Retry}

let page = Retry().run { fetch(address) }?          // up to 4 tries; the value, or the last error

let again = Retry(times: 6, first: 0.5, longest: 30.0, within: 120.0)
let sum = again.run({ bank.balance(account) }, next: { e -> if e == .busy { .again } else { .stop } })?
```

The pauses are 0.25, 0.5 and 1 s, each a little shorter by chance, so that programs that failed together do not come back
together. `next` says for an error whether trying again can help: `.again`, `.after(seconds)` or `.stop`.

**Only try again what may happen twice.** A question may. An order or a payment only with a key by which the other side
knows it again: the first try may have reached it, and only its answer was lost.

## Requests

```suraes
let answer = Retry().http { client.get(address) }?
```

This tries again without an answer, and after 408, 425, 429, 500, 502, 503 and 504, not before the server's `Retry-After`.
All other answers, and the last one, are yours to look at.

## A service that is down

```suraes
let bank = Breaker(after: 5, rest: 30.0)            // one for the service, shared by all tasks

when bank.run({ ask(account) }) {
    .ok(sum) -> show(sum)
    .err(.resting(seconds)) -> later()              // it was not asked at all
    .err(.error(e)) -> explain(e)
}
```

After 5 failures in a row callers get an error at once for 30 seconds, in place of waiting for their time limit. Then one
call may try whether it works again. `counts` says which errors mean that the service is down; "not found" does not. Both go
together: `again.run { bank.run { ask(account) } }`.

[examples/bank.sur](examples/bank.sur) shows it all.

## What it does not do

- Cut a try short that hangs: give the call a time limit, such as `Client(timeout: 10.0)`.
- Survive the end of the program: work that must be done some day belongs in [`jobs`](../jobs).
- Repeat a stream of values: `std.flow` has `retry` for that.
