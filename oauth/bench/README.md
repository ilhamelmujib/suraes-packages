# oauth benchmarks

ID token validation with the key set already cached: how many tokens a second one thread
(and four) can check, for ES256 and RS256 tokens. Each program makes its own token for the
same claims (`iss`, `sub`, `aud`, `exp`, `iat`, `nonce`, `email`), checks it once, then loops
for 2 s, three rounds, and reports the best.

| | what it checks per token |
|---|---|
| `suraes/` | `pkg.oauth` `verifyIdToken`: the key from the cache, signature, `iss`, `aud`, `azp`, `exp`, `nbf`, `iat`, `sub`, nonce |
| `go/` | [go-oidc](https://github.com/coreos/go-oidc) v3.14 `IDTokenVerifier.Verify` with a `RemoteKeySet` (fetched once from a local server, then cached): signature, `iss`, `aud`, `exp`, and the algorithm; the nonce compared by the program |
| `rust/` | the [openidconnect](https://crates.io/crates/openidconnect) crate 4.1 `IdToken::claims` with the key set in memory (the crate does not fetch or cache keys): signature, `iss`, `aud`, `exp`, `iat`, the nonce through the callback |

```sh
SURAES=suraes sh bench/run.sh        # builds and runs the three, prints "implementation alg threads ops/s"
```

The libraries do not do the same amount of work (go-oidc leaves the nonce to the caller;
openidconnect does not fetch keys), and the numbers are for one machine (Apple M5, macOS 26,
suraes 0.7.0-dev, Go 1.27, Rust 1.98). Read the table in the README with that in mind.
