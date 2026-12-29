# consul

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/consul-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Services that find each other, also while Consul is away:** HashiCorp Consul with a list of healthy instances in memory, programs that register again when the agent forgot them, your own structs under keys, and locks where Consul itself refuses the write of one who lost them.

```sh
suraes add consul           # or consul@0.1.0
```

Needs Suraes 0.7. Checked with Consul 2.1.

```suraes
import pkg.consul

fun main() fails {
    let c = consul.connect()?                       // the agent on this computer

    let here = c.register("shop", port: 8080)?      // others find us, as long as we live
    let mail = c.service("mail")?                   // the healthy ones, kept up to date

    let at = mail.pick()?
    print("mail is at {at.place()}")                // 10.0.0.5:2525
    here.release()
}
```

`connect` reads the same variables as the command `consul`: `CONSUL_HTTP_ADDR`, `CONSUL_HTTP_TOKEN`, `CONSUL_HTTP_SSL`, `CONSUL_CACERT` and the others; or give `address:`, `token:`, `datacenter:`, `roots:` and `identity:`.

## To be found

| | |
|---|---|
| `check: .alive(15.0)` | the program says that it is well, three times in 15 seconds; this is the default |
| `check: .http("http://10.0.0.5:8080/health", every: 10.0)` | Consul asks it |
| `check: .tcp("10.0.0.5:8080", every: 10.0)` | Consul connects to it |
| `check: .none` | well as long as its computer is |

With `tags:`, `meta:`, `weight:` and `address:`. When the agent was started again and has forgotten the program, it is registered again. A program that died without a word is taken for ill after its time, and forgotten ten minutes later (`goneAfter:`).

`here.say(.warning, "the disk is nearly full")` tells how it is. `here.pause("an update")` sends nobody here any more while what runs can end, and `here.resume()` ends that.

## To find

`c.service("mail")` asks Consul once and then hears of each change. `all()` and `pick()` read memory, so they cost nothing and go on while Consul is away; `isConnected()` tells whether the list may be old.

`pick()` takes them in turn, a heavier one more often. When one does not answer, `mail.avoid(at)` leaves it out for ten seconds, which is sooner than Consul can know. `tag:`, `near: true`, `withWarning: true` choose; `onChange:` is told each new list; `waitFor(2)` waits until so many are there.

## Keys

| | |
|---|---|
| `get(key)`, `getText`, `entry` | a struct, a text, or the bytes with their version; `nil` when there is nothing |
| `put(key, value)`, `putText`, `putBytes` | up to 512 KB |
| `create(key, value)` | only if nothing is there; whether it was |
| `list(prefix)`, `keys(prefix, separator: "/")` | |
| `delete(key)`, `deleteAll(prefix)` | |

What is read is what the servers agreed on. A change that was sent and got no answer is the error `.unknown`: it may have been made, and the package does not make it twice behind your back.

```suraes
c.update("visits") { n: Int? -> ok(some((n ?? 0) + 1)) }?

c.transact { tx ->
    let from: Int = tx.get("accounts/ann")? ?? 0
    let to: Int = tx.get("accounts/bob")? ?? 0
    tx.put("accounts/ann", from - 10)?
    tx.put("accounts/bob", to + 10)?
    ok(())
}?
```

The writes are made together, and only if nobody changed what was read; otherwise the block runs again. Such a change on a condition can be sent again when an answer gets lost, because at most one of them is made. Consul takes 128 steps at once, and each key that is read or written is one. The keys are read one after the other, so the block may see two that do not belong together; then its writes are refused and it runs again.

## Changes

```suraes
let flags = c.mirror("flags/")?            // in memory, and kept up to date
let isOn: Bool = flags.get("flags/new-search")? ?? false

c.watch("config/").run { ch ->
    print("{ch.key()} {if ch.isDeleted { "is gone" } else { ch.entry.text() }}")
}?                                         // until stop(), from another task
```

They go on over broken connections and servers that go. Consul tells what is there now and not each step on the way: a key that is written several times within moments may be told once, with its last value.

## Locks

```suraes
c.withLock("report", wait: 30.0) { held ->
    let n = countEverything()
    held.transact { tx -> tx.put("report/total", n)? }
}?

c.lead("cron", who: hostname) { held ->    // on one program at a time
    while held.isHeld() {
        runWhatIsDue()
        time.sleep(1.0)
    }
}
```

A program can stand still at any moment, and go on after others have its lock. So `held.transact` lets Consul make the writes only if the lock is still held at that moment. For other places `held.token` grows with each holder: let them refuse a lower one.

Usually a lock of Consul also ends when its computer is not heard for a moment, and the holder does not know. Here it depends on its time alone (`ttl:`, 15 seconds), so `held.isHeld()` is false before others can have it, unless somebody ends the session by hand.

The command `consul lock jobs` and `c.hold("jobs/.lock")` stand before the same door. Consul has no line: of those who wait, any may be the next. `holder(name)` gives what the holder said about itself (`who:`).

## What was tried

The tests run against Consul 2.1.1, and against a server of our own for lost answers and an index that goes back. Then, for 50 seconds, four tasks counted, three wanted the same lock and a mirror looked on, while of three servers one was killed, one frozen, and the agent of the program itself killed and started again. 1207 counts were made and 1207 were there; nobody was in the lock beside another; the mirror had the last value; the longest wait was under 6 seconds. TLS with certificates of clients, tokens that are not allowed to, and `consul lock` were tried by hand.

Its speed is not measured. Not there: sockets of Unix (`unix://`), the mesh with its proxies and intentions, prepared queries, events, and what operators do; `consul` itself is for those.

## Trademarks

This is an independent client for [HashiCorp Consul](https://www.hashicorp.com/products/consul), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by HashiCorp. Consul and the Consul logo are trademarks of HashiCorp.
