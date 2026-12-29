# kubernetes

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/kubernetes-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**A roll-out that says why it does not get ready, and changes that are told once:** what runs in a cluster as your own structs, manifests applied, logs, commands in a pod, and watching.

```sh
suraes add kubernetes           # or kubernetes@0.1.0
```

Needs Suraes 0.7.

```suraes
import std.fs
import pkg.kubernetes
import pkg.kubernetes.{Meta}

@derive(Json)
struct Phase {
    phase: String = ""
}

@derive(Json)
struct Pod {
    metadata: Meta
    status: Phase
}

fun main() fails {
    let k = kubernetes.connect()?

    k.apply(fs.readText("shop.yaml")?)?
    k.ready("deployments/shop")?

    let pods: [Pod] = k.list("pods", label: "app=shop")?
    for p in pods {
        print("{p.metadata.name}: {p.status.phase}")
    }
}
```

## Which cluster

`connect()` takes the one that `kubectl` uses: the files of `KUBECONFIG`, or `~/.kube/config`. In a pod without such a file it uses the account of the pod. `context:` names another one, `config:` is
the path or the text of a file, and `namespace:` another namespace than that of the context.

Tokens, files with tokens, certificates (with a P-256 or an RSA key) and programs that give a token, as those of the big clouds do, all work. A program that gives a certificate does not.

## Objects are your structs

A struct has the fields that you need, with the names that they have in Kubernetes; the others are left out. `Meta` is there for `metadata`. A kind is named as with `kubectl`: `pods`, `pod`, `po`,
`deployments.apps`, and the same for kinds that were added to the cluster. An object is `deployments/shop`.

| | |
|---|---|
| `get(what)` | the object, or `nil` when it is not there |
| `list(kind, label:, field:)` | all of them, however many there are |
| `apply(manifest)` | as `kubectl apply --server-side`; many objects in one text are fine |
| `patch(what, json)` | changes the fields that are named |
| `scale(what, 3)`, `restart(what)` | |
| `delete(what, patience: 30.0)` | and waits until it is gone; that it was not there is no error |
| `call("GET", "/version")` | any other request |

`space:` says which namespace, and `"*"` all of them.

`apply` names every field that it sets as its own. A field that belongs to another program is an error, for which `e.isConflict()` is true, until you say `force: true`. `isTrial: true` only asks
whether the cluster would take it.

## Ready, or why not

`ready("deployments/shop")` waits until all copies run in the newest form; for a job until it is done, and for anything else until it says so. When that cannot be, you get the reason, with
the last lines of the container:

```
kubernetes: deployments/shop is not ready: shop-6c49fb5f59-wcqfw: CrashLoopBackOff: it ended with 3 and was started 4 times. It wrote:
no database
```

An image that is not there, or a container that ends again and again, ends the waiting before `patience` (120 s) is over. A container that ends right after its start looks ready to Kubernetes for a moment, so
it has to stay ready for 2 seconds; `steady:` is another number of them.

## Logs and commands

```suraes
print(k.log("deployments/shop", tail: 100)?)

k.follow("deployments/shop") { line ->
    print(line)
    !line.contains("ready")            // false ends it
}?

let r = k.exec("deployments/shop", ["sh", "-c", "wc -c"], input: "hello")?
print(r.code, r.text())
```

A name with a kind before it stands for one of its pods that run; without one it is the name of a pod. A code other than 0 is no error. Give `input` only to a command that reads it to the end: when it stops
before, the cluster now and then breaks off before it tells the code (`kubectl` has the same).

## Watching

```suraes
k.watch("pods", label: "app=shop") { c: Change[Pod] ->
    when c {
        .added(p) | .changed(p) -> print("{p.metadata.name}: {p.status.phase}")
        .gone(name) -> print("{name} is gone")
        .settled -> print("that was all there is now")
    }
    true
}?
```

It goes on when the connection breaks, and when the cluster has forgotten where it was: then it compares, and tells what came, changed and went meanwhile. Nothing is told twice.

A `Cluster` is shared by all tasks of a program. A request that did nothing, or does no harm when it is done twice, is tried again when the cluster is busy or away.

## What was tried

The tests run against Kubernetes 1.37 (k3s) with P-256 and RSA certificates, and from a pod with its own account; failures of the network against a server of our own. **The clusters of the big clouds, and
older versions, were not tried.** `exec` needs Kubernetes 1.30 or newer. Port forwarding and copying files are not there yet.

## Trademarks

This is an independent client for [Kubernetes](https://kubernetes.io/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the Kubernetes project. Kubernetes® is a registered trademark of LF Projects, LLC.
