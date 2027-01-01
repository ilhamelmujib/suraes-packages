# etcd

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.1" src="https://img.shields.io/badge/etcd-v0.1.1-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A lock that a write can prove:** etcd with your own structs under its keys, changes of which none is missed, and locks where etcd itself refuses the write of one who lost them.

```sh
suraes add etcd             # or etcd@0.1.1
```

Needs Suraes 0.7, and etcd 3.4 or later (checked with 3.7).

```suraes
import pkg.etcd

@derive(Json)
struct Web {
    port: Int
    greeting: String = "hello"
}

fun main() fails {
    let e = etcd.connect("http://10.0.0.1:2379, http://10.0.0.2:2379, http://10.0.0.3:2379")?
    e.put("config/web", Web(port: 8080))?
    let web: Web? = e.get("config/web")?
    print(web?.port ?? 0)
}
```

One server is used at a time, and the next one when it is lost, also when it hangs without a word. For a cluster that asks who one is: `connect(user: "ann", password: …)`, and for a certificate `tls: tls.Config(identity: …)`.

## Keys

| | |
|---|---|
| `get(key)`, `getText`, `entry` | a struct, a text, or the bytes with their revisions; `nil` when there is nothing |
| `put(key, value)`, `putText`, `putBytes` | gives the revision |
| `create(key, value)` | only if nothing is there; whether it was |
| `list(prefix)`, `count(prefix)` | all as they were at one moment, however many |
| `delete(key)`, `deleteAll(prefix)` | |

What is read is what the cluster agreed on. A change that was sent and got no answer is the error `.unknown`: it may have been made, and the package does not make it twice behind your back.

## Several as one

```suraes
e.update("visits") { n: Int? -> (n ?? 0) + 1 }?

e.transact { tx ->
    let from: Int = tx.get("accounts/ann")? ?? 0
    let to: Int = tx.get("accounts/bob")? ?? 0
    tx.put("accounts/ann", from - 10)?
    tx.put("accounts/bob", to + 10)?
}?
```

All that is read is from the same moment. The writes are made together, and only if nobody changed what was read, or put a key into a list that was read; otherwise the block runs again. etcd takes 128 keys at once unless told otherwise.

## Changes

```suraes
let flags = e.mirror("flags/")?            // in memory, and kept up to date
let isOn: Bool = flags.get("flags/new-search")? ?? false

e.watch("config/").run { c ->
    print("{c.key()} {if c.isDeleted { "is gone" } else { c.entry.text() }}")
}?                                         // until stop(), from another task
```

Reading a mirror asks nobody, so it goes on while etcd is away; `isConnected()` tells whether it may be old.

A watch goes on where it was when a connection breaks. When etcd has forgotten the changes since then, the state is compared, and each key that differs is told once.

## Who is there

```suraes
let here = e.present("services/web/{id}", Web(port: 8080), ttl: 10.0)?
```

The key is there as long as the program lives, and goes 10 seconds after it died. Others find it with `list`, `watch` or `mirror`. When etcd was away for too long, it is put there again.

## Locks

```suraes
e.withLock("report", wait: 30.0) { held ->
    let n = countEverything()
    held.transact { tx -> tx.put("report/total", n)? }?
}?

e.lead("cron", who: hostname) { held ->    // on one program at a time
    while held.isHeld() {
        runWhatIsDue()
        time.sleep(1.0)
    }
}
```

A program can stand still at any moment, and go on after others have its lock. So `held.transact` lets etcd make the writes only if the lock is still held at that moment. For other places `held.token` grows with each holder: let them refuse a lower one.

Those who wait get the lock in the order in which they came. `etcdctl lock` and etcd's own library for Go stand in the same line. `holder(name)` gives what the holder said about itself (`who:`).

etcd can also take a lock away early: in one of our trials, right after a server that had been frozen came back, it said that a lock had ended which was renewed in time. `held.isHeld()` was false at once then.

## What was tried

The tests run against a cluster of three servers of etcd 3.7.5, and against small servers of our own for lost answers, old passes and a server that hangs. Then a program counted, watched and held a lock while the servers were
killed, frozen and started again one after the other: no count was lost or made twice, the watch missed none, and the longest wait was under 4 seconds. TLS, certificates of clients and accounts were tried by hand.

Its speed is not measured yet. Members, snapshots, alarms and accounts are for `etcdctl`.

## Trademarks

This is an independent client for [etcd](https://etcd.io/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the etcd project. etcd is a trademark of The Linux Foundation.
