# ssh

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/ssh-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Other computers over SSH: commands, files, tunnels.** It does what Paramiko and Go's `x/crypto/ssh` do, reads `~/.ssh/config` as `ssh` does, and needs neither OpenSSH nor OpenSSL on this computer.

```sh
suraes add ssh                  # or ssh@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.ssh

fun main() fails {
    let web = ssh.connect("deploy@web1.example.com")?
    print(web.run("uptime")?)

    (web.files()?).upload("dist", "/srv/shop")?
    web.run("sudo systemctl restart", ["shop"])?
    web.close()
}
```

## Commands

| | |
|---|---|
| `run("df -h /")` | what it wrote; an error with its code and its last words when it fails |
| `run("tar -xzf", [file, "-C", folder])` | words of yours behind the command |
| `output("…")` | the code, and both outputs as bytes, also when it failed |
| `start("journalctl -f")` | goes on: `while let line = log.line() { … }`, `write`, `stop("TERM")`, `wait` |

**A name cannot become a command.** What stands in the list arrives as one word each, whatever is in it: `web.run("rm", ["; rm -rf /"])` looks for a file with this name. For a command that you put together yourself there is `ssh.quoted(text)`.

`input:` is what the command reads, `env:` are variables for it, and `timeout:` ends it. Many tasks can run commands at the same time, over one connection.

## Files

`web.files()?` gives them, over SFTP: `read`, `readText`, `write`, `writeText`, `upload`, `download`, `list`, `info`, `exists`, `makeFolder`, `rename`, `remove`, `removeFolder(path, hasAll: true)`, `setMode`, `link`, `fullPath`.

**Nobody ever sees half a file.** What is written goes beside its place first and is put there in one step, so a connection that breaks leaves the old file as it was. A file that was there keeps who may read it, and a link stays a link. `upload` and `download` take folders too.

## Tunnels

```suraes
let door = web.tunnel("localhost:5432")?          // a database that only the server reaches
let db = postgres.connect("postgres://app@{door.address}/shop")?
```

`web.expose("localhost:3000")?` is the other way round: a port of the server leads to this computer.

## Who the server is

The server has to be in `~/.ssh/known_hosts`, as with `ssh`. When it is not, or has another key than before, nothing is sent to it, and the error shows its fingerprint and says what to do.

| `trust:` | |
|---|---|
| `.known` | the usual |
| `.new` | one that was never seen is taken and written down; one that has changed is refused |
| `.key("SHA256:…")` | it has this key: good for a program in a container |
| `.anyone` | only for a test on your own computer |

A server with keys of several kinds is asked for the kind that is known of it, so that a server that `ssh` knows is known here too.

## Logging in

Without more words it tries the keys of the agent (`ssh-agent`, 1Password, Secretive), those of `~/.ssh/config`, and `~/.ssh/id_ed25519`, `id_ecdsa` and `id_rsa`. Or you say what it is to take, and it tries nothing else:

```suraes
ssh.connect("web1", key: ssh.keyFile("deploy_key")?)?
ssh.connect("web1", key: ssh.readKey(secret, passphrase: "…")?)?      // out of a store of secrets
ssh.connect("web1", password: "…", answer: { question -> code() })?    // and a code of an app
```

When nobody is let in, the error says what was tried and what the server takes. `ssh.newKey("deploy@ci")` makes a key: `publicLine()` is for the server, `file()` for a file of yours.

Of `~/.ssh/config` it knows `Host`, `HostName`, `Port`, `User`, `IdentityFile`, `IdentitiesOnly`, `IdentityAgent`, `ProxyJump`, `ProxyCommand`, `UserKnownHostsFile` and `Include`. `Match` counts only as `Match all`. `through: other` goes over a server that you are logged in to.

## Safety

- What is sent today cannot be read by a quantum computer of tomorrow: keys are agreed on with ML-KEM-768 and X25519 together (`mlkem768x25519-sha256`), as OpenSSH does since version 10. Older servers get X25519 or ECDH.
- AES-GCM and ChaCha20-Poly1305 only, and the strict order of packets that stops the Terrapin attack. No SHA-1 in signatures, and no RSA keys below 2048 bits. A server that has nothing better is refused, and the error lists what it has.
- New keys are made after each gigabyte.
- ML-KEM and SHA-3 are written in this package. They give the same results as OpenSSL 3.6 and work with OpenSSH; nobody outside has looked them over.

## Speed

300 MB over SFTP to OpenSSH 10.3 on the same MacBook, in turns, three times, while it did other things too. MB a second, the lowest and the highest:

| | ssh (Suraes) | `sftp` | Paramiko 5.1 |
|---|---|---|---|
| download | 216 to 887 | 70 to 173 | 76 to 195 |
| upload | 65 to 169 | 69 to 200 | 113 to 170 |

Logging in and short commands take as long as with Paramiko: most of that is the server.

## Not in it

Being a server, certificates, keys in hardware but through an agent, the curve P-521, compression, the older AES-CTR and CBC ciphers, handing on the agent, X11. A server that wants these is told so in the error.

Tested against OpenSSH 10.3 on macOS (arm64 and x86-64), and passwords against servers made with Paramiko. Not tried: Windows, 1Password and Secretive, Dropbear and other servers.

[examples/deploy.sur](examples/deploy.sur) brings a website to a server and goes back when it does not answer.

## Licence

Apache 2.0. OpenSSH is made by the OpenBSD project, which has nothing to do with this package.

## Trademarks

This is an independent client for [OpenSSH](https://www.openssh.com/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the OpenBSD project. OpenSSH and its fish Puffy belong to the OpenBSD project.
