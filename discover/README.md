# discover

Programs in the same network find each other, with no address typed in: two copies of your app, an app and its server on a desk, a printer. It speaks what others call
Bonjour, Zeroconf or mDNS, so it also finds what is not written in Suraes, and is found by it.

```sh
suraes add discover            # writes discover = "0.1" in suraes.toml
```

One says that it is here:

```suraes
let l = net.listen("0.0.0.0:8080")?
let here = discover.announce("_ledger._tcp", name: "Ana's laptop", port: 8080, facts: ["version": "1.4.0"])?
print(here.name)          // `Ana's laptop (2)` when the first was taken
```

The other looks:

```suraes
let finder = discover.find("_ledger._tcp", onChange: { services ->
    for s in services { print("{s.name} at {s.address}, version {s.facts.get("version") ?? "?"}") }
})?
```

`onChange` gets the whole list each time that something comes or goes; `finder.services()` is the list now. For a program that looks once:
`discover.search("_http._tcp", seconds: 2.0)?`.

**Keep what `announce` and `find` return**, in your app's state: when it is gone, or you call `stop()`, the announcement is taken back and the search ends.

`_ledger._tcp` is a name of your own for what your program speaks: up to 15 small letters, digits and `-`, then `._tcp` or `._udp`. The same in all your programs.

## Anyone can say anything

In a café, everyone in the network sees the names and facts you announce, and can announce "Ana's laptop" too. So put no secret in the facts, and make sure who it is once
connected: with a code that both screens show, or a key from the first time.

## On each system

| System | How | What is asked for |
| --- | --- | --- |
| macOS, iOS | the system's own service | the person is asked once whether the app may look at the local network |
| Linux, Windows | messages of its own, on UDP port 5353 | a firewall may have to let that port in |
| Android | messages of its own | see below |
| In a browser | not possible | |

For an app on iOS or macOS, say why in `suraes.toml`, and name the kinds. iOS gives an app nothing without this:

```toml
[app.network]
why = "To find your other devices"
services = ["_ledger._tcp"]
```

When the person said no, `finder.problem()` tells it in words, and `search` and `announce` give an error. It goes on trying, for when they change their mind.

**Android is not ready.** Many phones keep such messages from an app that does not hold a lock for them, which this package does not take yet.

## Good to know

- Only the same network: not through a router, and not where a guest network keeps devices apart.
- One that leaves with `stop()` is gone at once for the others. One that crashes or loses its network is gone after two minutes at most.
- After a change of network it looks and announces again by itself.
- Its own messages go over IPv4. Addresses of both kinds are found; `address` is the one most likely to work, `addresses` has all.
- Tried on macOS, both the system's way and its own messages, with the `dns-sd` tool of macOS on the other side. It compiles for iOS, Linux and Windows but was not run there.
