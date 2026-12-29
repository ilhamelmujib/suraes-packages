# vault

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/vault-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Passwords that never end while you use them:** HashiCorp Vault and OpenBao, with secrets as your own structs, accounts that are renewed and replaced in time, encryption and certificates.

```sh
suraes add vault           # or vault@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.vault
import pkg.vault.{Kept}

@derive(Json)
struct Mail {
    user: String
    password: String
}

@derive(Json)
struct Account {
    username: String
    password: String
}

fun main() fails {
    let v = vault.connect()?

    let mail: Mail? = v.get("secret/shop/mail")?
    print(mail?.user ?? "no mail yet")

    let db: Kept[Account] = v.keep("database/creds/shop")?
    let account = db.value()?              // ask again whenever you open a connection
    print(account.username)
}                                          // the account is given back here
```

## Which server, and who asks

`connect()` reads what the command `vault` reads: `VAULT_ADDR`, `VAULT_TOKEN` or the file that `vault login` left, `VAULT_NAMESPACE`, `VAULT_CACERT`, `VAULT_CLIENT_CERT` and `VAULT_CLIENT_KEY`; or the same with
`BAO_` before them. A program on a server says who it is:

```suraes
let v = vault.connect(address: "https://vault.home:8200", login: .appRole(role: id, secret: secret))?
```

| `login:` | |
|---|---|
| `.appRole(role:, secret:)` | |
| `.kubernetes("shop")` | the account of the pod |
| `.jwt(role:, token:)` | a token of GitHub Actions, GitLab, … |
| `.password(user:, password:)` | |
| `.certificate("web")` | the certificate given as `identity:` |
| `.token("…")`, `.tokenFile("…")` | one that is there already; a file is read again, as Vault Agent changes it |

`loginAt:` is the path where that way is mounted, when it is not the usual one. The token is renewed as long as the program runs. When it cannot be renewed any more, or was taken back, the program logs in again, and
requests do not notice. No error message has a token or a secret in it.

## Secrets

A path is what the command `vault` takes, without the `data/` inside. Stores with and without versions both work; which one it is, the package finds out.

| | |
|---|---|
| `get(path)` | the struct, or `nil` when there is none |
| `look(path, version: 2)` | with its version and time |
| `put(path, value)` | a new version |
| `put(path, value, ifVersion: 2)` | only when 2 is still the newest; else `e.isConflict()` |
| `edit(path) { m: Mail -> m.with(password: new) }` | read, change, write; again when somebody else was faster |
| `list(path)`, `versions(path)` | |
| `delete(path)`, `restore(path, 3)` | and back |
| `destroy(path, [1, 2])`, `erase(path)` | gone for good |

## Accounts that are lent

An account that Vault makes for you ends after a while. `keep` gets one and sees to it: it is renewed, and when it cannot be renewed any more there is a new one before the old one ends. The old one is left to end by itself,
as connections may be using it. When nobody has the `Kept` any more, the account is given back.

What was lent with a token ends with that token. So when the program had to log in again, `keep` gets a new account too, however long the old one would have lasted.

When Vault is away, all goes on with what is there until it ends, and nobody waits.

## Encryption, signatures, certificates

```suraes
let c = v.encrypt("orders", "4111 1111".bytes())?       // vault:v1:…; the key never leaves Vault
let plain = v.decrypt("orders", c)?
let newer = v.rewrap("orders", c)?                      // after the key was changed

let s = v.sign("releases", file)?
v.verify("releases", file, s)?                          // true

let cert = v.certificate("pki/web", "shop.example", hours: 24.0)?
tls.server(conn, tls.ServerConfig(identity: cert.identity()?))?
```

`wrap(value)` gives a token with which one can take the value out once, by `unwrap(token)`. `call("GET", "sys/mounts")` sends any other request.

## What was tried

The tests run against Vault 2.2.3 and OpenBao 2.7.4, with accounts of PostgreSQL, and against a server of our own for what goes wrong. `.kubernetes`, `.jwt` and `.certificate` were checked only by the requests they send, and
**HCP Vault, namespaces and clusters of several servers were not tried.**

## Trademarks

This is an independent client for [HashiCorp Vault](https://www.hashicorp.com/products/vault), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by HashiCorp. Vault and the Vault logo are trademarks of HashiCorp.
