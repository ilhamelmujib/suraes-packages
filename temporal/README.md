# temporal

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/temporal-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A function that comes to its end, whatever happens to the program that runs it:** Temporal workflows and activities as plain functions with your own structs. And you may change the program while workflows run: steps are found by their names, not by their order.

```sh
suraes add temporal         # or temporal@0.1.0
```

Needs Suraes 0.7, and a Temporal server: `temporal server start-dev` on your own computer (checked with 1.33).

```suraes
import std.json as js
import pkg.temporal
import pkg.temporal.{Activity, Workflow}

@derive(Json)
struct Order {
    number: String
    email: String
}

fun order(w: Workflow, o: Order) fails -> String {
    let receipt: String = w.run("pay", o)?         // tried again until it works
    w.sleep(3.0 * 86400.0)?                        // three days; the program need not run
    w.run[Order, ()]("askForReview", o)?
    receipt
}

fun pay(a: Activity, o: Order) fails -> String {
    "receipt for {o.number}"                       // a.key is the same in every try
}

fun askForReview(a: Activity, o: Order) fails -> () {
    print("to {o.email}: how was it?")
}

fun main() fails {
    let t = temporal.connect("localhost:7233")?
    let w = t.worker("orders")
    w.workflow("order", order)
    w.activity("pay", pay)
    w.activity("askForReview", askForReview)
    w.run()?                                       // until w.stop(), from another task
}
```

Another program, or the same one, starts it:

```suraes
let h = t.start("order", "order-1042", o, "orders")?   // nothing is started twice
let receipt: String = h.result()?
```

[orders.sur](examples/orders.sur) is a whole one, to be killed at any moment.

## In a workflow

A workflow is played again from its beginning whenever there is news, and what it did before is answered from its history. So it does the same again: the time, chance and everything outside come through `w`.

| | |
|---|---|
| `run(name, input, key:, limit:, within:, tries:, queue:)` | an activity, and its result |
| `begin(…)` | the same, without waiting: `isDone()`, `get()`, `cancel()` |
| `sleep(seconds)`, `timer(name, seconds)` | seconds or years |
| `wait(signal, timeout:)` | the next signal of a name, or `nil` when none came in time |
| `until(timeout:) { a.isDone() \|\| b.isDone() }` | whatever is true first |
| `show(name, value)` | what `ask(name)` from outside gets |
| `once(name) { … }` | something small whose result is kept, without an activity |
| `now()`, `random()` | the same at every play |
| `child(workflow, id, input)`, `beginChild`, `tell(id, signal, value)` | other workflows |
| `return w.again(input)` | a new run with an empty history, for what goes on for ever; `isLong()` says when |

**Pass errors on with `?`.** When a worker lets go of a workflow, everything that waits fails with `.released`, and the function ends without a trace; another play goes on. A workflow that catches every error sees that one too, and has to let it pass.

### Changing a program

A step belongs to its name: `pay`, the second one `pay#2`, or `pay:1042` with `key: "1042"`. So steps may be moved, added and removed while workflows run: one that is new is made when a workflow reaches it, one that is gone is not missed. In a loop, give a `key`. A step that gets another name is a new step, and is done again.

A panic, a result that does not fit its struct any more, or a workflow that no worker knows stops the workflow and does not end it. It goes on as soon as a repaired program runs, and the log says what is wrong. An error that the function returns ends it.

## In an activity

| | |
|---|---|
| `key` | the same in every try, for services that take a key so that nothing is done twice |
| `attempt`, `workflowId` | |
| `note(value)`, `noted()` | how far it is, for the next try |
| `isStopped()` | whether nobody wants the result any more, or the program is about to end |
| `giveUp(message, type:)` | fails for good, without another try |

An activity may run twice: when the program dies after the work and before the answer. That is what `key` is for. The worker says every ten seconds that it is at it, by itself; when it dies, another one has the activity after 30 seconds, and not only after `limit`.

`Tries(most: 5, pause: 1.0)` says how often. Without it, an activity is tried until it works.

## From outside

`start` has `existing: .join` (the handle of the one that runs), `.refuse` or `.replace`, a `delay`, a `limit` and `isOnce`. `startWith` sends a signal and starts the workflow if there is none, both or nothing. `t.handle(id)` finds one again, and has `result`, `signal`, `ask`, `cancel`, `terminate` and `status`.

A cancelled workflow can tidy up: what waits fails with `.cancelled`, and `w.shielded { … }` still works.

For Temporal Cloud: `temporal.connect("https://…:7233", namespace: "shop.a1b2c", key: …)`, or with a certificate `tls: tls.Config(identity: …)`.

Values are written as JSON, as Temporal's own libraries do, so that a workflow in Suraes can use activities in Go, Java, Python or TypeScript, and the other way round.

## Errors

`TemporalError`: `.failed(name, type, message)` of an activity or a workflow, `.timedOut`, `.cancelled`, `.terminated`, `.released`, `.refused(code, message)` by the server (with `isRunning()` and `isMissing()`), `.connect`, `.shape` (a value does not fit the struct), `.invalid`.

## What was tried

The tests run against the server 1.33 of `temporal server start-dev`, on macOS (arm64 and x86-64) and Linux (arm64). Without a server, 60 workflows get their answers in 60 different orders. By hand: a worker that was killed 20 times while 20 orders went through, all of which ended and were paid once; and one killed in the middle of a payment, which was made 30 seconds later with the same key.
And together with the Python library 1.38.0 of Temporal: a workflow here used activities there, and one there used activities here, with their errors.

Not tried: Temporal Cloud, a server with TLS, and a cluster of several servers.

A worker gets the whole history for each step, and keeps none in memory. In one trial against the development server, a workflow of 100 steps took 9.1 seconds; with the Python library it took 10.1, and 21.3 without its memory. Nearly all of that is the time of the server. Long histories cost more: use `again` when `isLong()` says so.
Updates, schedules, Nexus, search attributes, versions of workers and encrypted values are not there.

## Trademarks

This is an independent client for [Temporal](https://temporal.io/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Temporal Technologies. Temporal is a trademark of Temporal Technologies Inc.
