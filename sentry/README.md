# sentry

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/sentry-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**What goes wrong in a program that runs, told to Sentry:** errors with what led to them, panics and crashes with the functions they happened in, and jobs that did not run.

```sh
suraes add sentry           # or sentry@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.sentry

fun pay(order: Int) fails -> Int {
    if order == 17 { err(Error.msg("shop: order {order} is gone")) } else { ok(order * 1000) }
}

fun main() fails {
    let errors = sentry.start(release: "shop@1.4.0", folder: "/var/lib/shop")?     // SENTRY_DSN
    defer {
        errors.stop()
    }

    errors.note("cart opened", data: ["items": "3"])
    let sum = errors.watch { pay(16) }?                // an error is reported, and passed on
    print(sum)
}
```

Without a DSN nothing is sent and nothing fails, so the same program runs on your own machine. `SENTRY_RELEASE` and `SENTRY_ENVIRONMENT` are read too.

## Errors

| | |
|---|---|
| `report(error)` | tells of an error that the program got over; gives the id of the event |
| `watch { … }` | runs the block, reports its error and passes it on |
| `message(text, level:)` | something that is no error |
| `note(text, data:)` | what happened before; the last hundred go with the next error |
| `with(user:, tags:, request:, about:, trace:)` | the same client that knows more, for one request or job |

`with` makes a new client and leaves the old one as it is. So the notes and the user of two requests that run at once never mix, and there is no global state.

In a server:

```suraes
let here = errors.with(user: account.id, request: Request(method: req.method, url: req.url, headers: req.headers))
here.watch { answer(req) }?
```

**Secrets stay here.** Headers, parts of the query, tags and data whose name sounds like one (`Authorization`, `Cookie`, `access_token`, `password`, …) are sent as `[removed]`, and so is
a name and password in an address. Bodies are never sent. The text of an error is sent as it is: put no secret into one.

**It is never in the way.** No call waits for the network, and none fails. A task of its own sends. When Sentry is away or has enough, events are dropped, counted (`dropped()`), and
Sentry is told how many, as it asks for.

## Panics and crashes

With a `folder`, the Suraes runtime writes down each panic and each fatal signal as it happens:

- a panic that ends **a task** is reported about a second later, while the program goes on;
- what ends **the program** is reported by its next start, with the release that it happened in.

```
panic: index 3 out of bounds (length 3)
  main
  total
  Shop.price      src/main.sur:18:33
```

The names of the functions come from the program itself, so there is nothing to upload. They are left out for a program that was stripped, or that was replaced by another build before the
next start. Only the place of the panic has a line. Small functions are built into those that call them and are missing.

Several programs may use the same folder. It has to outlive the program: in Kubernetes that is a volume, as a container that is started again has forgotten its files. Notes and the user are
not part of these reports. Crashes are written down on macOS and Linux, not on Windows yet.

## Jobs

```suraes
errors.job("nightly-report", every: .crontab("0 3 * * *", zone: "Asia/Jakarta"), longest: 20) {
    writeReport()?
}?
```

Sentry makes the monitor by itself, and tells you when the job did not run, took too long or failed.

## What was tried

Events were checked against the schema that Sentry publishes, and sent to a real [GlitchTip](https://glitchtip.com) 7.0.3, which speaks the same protocol; it stored and grouped them. Panics and a
bad memory access were tried on macOS (arm64) and Linux (arm64). **It was not tried with sentry.io yet,** and GlitchTip has no monitors for jobs. Traces are not part of this package: Sentry
takes those of [`otel`](../otel).

## Trademarks

This is an independent client for [Sentry](https://sentry.io/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Sentry. Sentry is a registered trademark of Functional Software, Inc.
