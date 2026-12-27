# jwt

<p>
  <a href="CHANGELOG.md"><img alt="version 0.2.0" src="https://img.shields.io/badge/jwt-v0.2.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="algorithms" src="https://img.shields.io/badge/HS%20%C2%B7%20RS%20%C2%B7%20PS%20%C2%B7%20ES-256%2F384-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**JSON Web Tokens for suraes: sign and verify with HS256/384/512, RS256/384/512, PS256/384/512,
ES256 and ES384; keys from PEM, DER and JWK; JWKS sets and a JWKS client.** Pure suraes on
`std.crypto`: no OpenSSL, no C library. A verifier names the algorithms it accepts, a key is
bound to one family of algorithms, and every check of the claims (`exp`, `nbf`, `iat`, `iss`,
`aud`, `sub`, `typ`, `crit`, size limits) is on by default or one field away.

## Install

```sh
suraes add jwt                  # or jwt@0.2.0
```

jwt 0.2 needs suraes 0.7. With suraes 0.4 to 0.6, use jwt 0.1.3: `suraes add jwt@0.1.3`.

## Quick start

```suraes
import std.crypto
import pkg.jwt

@derive(Json)
struct Session {
    sub: String
    role: String
    exp: Int
}

fun main() -> Result[(), Error] {
    let key = jwt.generateHmac(jwt.Alg.hs256)           // 32 random bytes; keep them in a vault
    let token = jwt.sign(Session(sub: "ani", role: "editor", exp: jwt.now() + 900), key, jwt.Alg.hs256)?

    let verifier = jwt.Verifier(algs: [jwt.Alg.hs256], keys: [key], leeway: 5)
    let t = verifier.verify[Session](token)?             // checks the signature, `exp`, …
    print("{t.claims.sub} is an {t.claims.role}")
    ok(())
}
```

A failed check is a typed error: `e.kind()` is `"expired"`, `"badSignature"`, `"wrongAlgorithm"`,
… and `e.isInvalidToken()` says whether the client sent something bad (answer `401`) or the
program is wrong (a key that is too short, a key set that cannot be fetched).

## Benchmarks

Operations per second, in one process per run, on the same test keys (Apple M5, macOS,
best of 3 runs; higher is better). `suraes` is the development compiler (the one the next
release ships). [bench/](bench/) has the programs and
how to run them, [bench/RESULTS.md](bench/RESULTS.md) the CPU time per operation and the
memory. The libraries are the ones a program in each language would use: `jsonwebtoken` 10
with aws-lc-rs, golang-jwt v5 (Go's own crypto, assembly for P-256), jose 6 and
jsonwebtoken 9 on Node (OpenSSL) and PyJWT 2 with `cryptography` (OpenSSL).

<!-- bench:start -->

| Workload | suraes | jsonwebtoken (Rust) | golang-jwt v5 (Go) | jose (Node) | jsonwebtoken (Node) | PyJWT (Python) |
|---|---:|---:|---:|---:|---:|---:|
| HS256 sign | 1,452,728 | **1,804,403** | 912,850 | 56,349 | 103,472 | 129,637 |
| HS256 verify | 624,961 | **916,649** | 605,903 | 64,776 | 80,052 | 62,649 |
| decode + validate typed claims (HS256; exp, iss, aud, sub) | 601,804 | **912,184** | 603,253 | 63,469 | 79,670 | 62,292 |
| RS256 sign (2048-bit) | 1,437 | 2,192 | 1,575 | 2,947 | 3,082 | **3,172** |
| RS256 verify | 57,453 | **97,790** | 47,293 | 40,536 | 74,722 | 35,119 |
| PS256 sign | 1,434 | 2,182 | 1,569 | 2,935 | 3,061 | **3,153** |
| PS256 verify | 52,709 | **95,211** | 46,671 | 39,740 | 69,644 | 33,174 |
| ES256 sign | **67,981** | 63,025 | 63,065 | 30,807 | 49,562 | 60,253 |
| ES256 verify | **68,540** | 38,144 | 28,278 | 18,630 | 25,291 | 21,687 |
| JWKS parse (3 RSA + 3 EC keys, ready to verify with) | 8,504 | **302,115** | 198,675 | 19,967 | 20,783 | 26,135 |

Start: process start to the first token signed and checked (ms, lower is better): jose (Node) 30.0, jsonwebtoken (Node) 30.0, PyJWT (Python) 50.0

<!-- bench:end -->

**Where suraes wins and where it does not, and why.** ES256 signing and verification are
ahead of every other library here: `std.crypto.ec` runs P-256 on a machine-code kernel, and
an EC key read by this package keeps a prepared verifier (`ec.verifier`, with tables of
multiples of the key) so that a verification does a quarter of the doublings. HS256 signing
is second to Rust only (each key keeps its HMAC states, `crypto.hmacKey`); HS256
verification, which also reads the claims into a struct and checks them, is level with Go and
behind Rust. RS256 and PS256 verification are ahead of Go, jose and Python and behind Rust and
Node's jsonwebtoken (each key keeps its Montgomery context, `rsa.verifier`). RSA signing is
1.1 to 2.2 times slower than the others: the big-number code is `std.crypto`'s (Montgomery
products in machine code), but the other libraries have hand-written assembly for whole
operations (aws-lc, OpenSSL). The JWKS row builds, for each key, what it needs to verify
with (the Montgomery contexts and the P-256 tables, about 20 µs an EC key) and checks that
each point is on the curve; the other libraries do that on first use or not at all.
[Where the time goes](#where-the-time-goes) says what would change that.

## Algorithms

| `alg` | | Sign | Verify | Key |
|---|---|:-:|:-:|---|
| `HS256` `HS384` `HS512` | HMAC with SHA-2 | yes | yes | secret of at least 32, 48, 64 bytes |
| `RS256` `RS384` `RS512` | RSASSA-PKCS1-v1_5 | yes | yes | RSA, 2048 bits or more |
| `PS256` `PS384` `PS512` | RSASSA-PSS (MGF1, salt as long as the hash) | yes | yes | RSA, 2048 bits or more |
| `ES256` `ES384` | ECDSA P-256 / P-384 (RFC 6979 nonces) | yes | yes | EC on the matching curve |
| `none` | no signature | no | only if listed | none |
| `EdDSA` `ES512` | | planned | planned | needs Ed25519 and P-521 in `std.crypto` |

JWE (encrypted tokens), the JSON serializations of JWS, and unencoded payloads (`b64: false`)
are not supported; a five-part token is refused with `unsupported`.

## Keys

```suraes
let secret = jwt.Key.hmac(bytes)                         // HS*; at least 32 bytes for HS256, checked on use
let rsa = jwt.Key.fromPem(fs.readText("key.pem")?)?      // PKCS #1, PKCS #8, SPKI, SEC 1, a certificate
let ec = jwt.Key.fromJwk(text)?                          // RSA, EC and oct JWKs
let fresh = jwt.generateRsa(2048)?                       // about a second
let curve = jwt.generateEc("P-256", kid: "2024-06")?

rsa.toJwk()?                  // the public JWK; toJwk(includePrivate: true) adds the private members
rsa.toPem(includePrivate: true)?
rsa.thumbprint()              // RFC 7638, base64url SHA-256: a good `kid`
rsa.publicKey()               // what to publish
```

A token that names a `kid` is checked only with the key that has that `kid` (a key without one
is never tried for it), a token without one with every key that fits its algorithm. A key
belongs to one family: an `oct` key is for HS*, an RSA key for RS*/PS*, an EC key for the
ES* of its curve, and a JWK with `alg` is bound to that algorithm. A public RSA key cannot be
used as an HMAC secret, so the "alg confusion" attack has nothing to work with; `Key.hmacText`
also refuses text that looks like a PEM block or a JWK. Keys are checked when they are read:
an EC point must be on its curve (and match `d`), an RSA private key must be consistent
(`p * q = n`), an RSA key must have 2048 bits (`minRsaBits=` changes it), and P-521 or
`OKP` keys are said to be unsupported. Encrypted PEM files are not read.

## Tokens

```suraes
// sign: any `@derive(Json)` struct, or a map `[String: json.Value]` for claims without a fixed shape
let token = jwt.sign(claims, key, jwt.Alg.rs256, kid: "2024-06", typ: "JWT", headers: ["x-env": json.Value.str("prod")])?

var v = jwt.Verifier(algs: [jwt.Alg.rs256, jwt.Alg.es256], keys: jwkSet.keys)
v.issuers = ["https://auth.example.com"]       // `iss` must be one of them
v.audiences = ["my-api"]                       // `aud` (a string or a list) must contain one
v.leeway = 30                                  // seconds of clock difference for exp/nbf/iat
v.maxAge = 3600                                // since `iat`
v.required = ["exp", "sub", "jti"]             // claims that must be there (default: `exp`)
v.typ = "JWT"                                  // checked without case, `application/` ignored
v.understood = ["exp-ext"]                     // `crit` names the program knows
let t = v.verify[Claims](token)?               // t.header, t.claims
```

What a verifier does, in this order: refuses a token over `maxTokenSize` (16 KiB); splits it
in three base64url parts (no padding, no other characters, no spare bits set) and refuses a
JWE; reads the header (a JSON object, no repeated key at any level, nested at most 32 deep);
maps `alg` to an algorithm **and checks it is one the verifier lists**; refuses a `crit`
it does not understand; chooses the keys (`kid` if the header has one, else every key that
fits the algorithm) and checks the signature (constant-time compare for HMAC); then reads
the payload (a JSON object, no repeated key) and checks `exp`, `nbf`, `iat`, `iss`, `aud`,
`sub`, `typ` and `cty`. `verifier.verifyJws(token)` stops after the signature, for payloads
that are not claims. `jwt.peek(token)` reads a token without checking anything (to find the
`kid` or the issuer before choosing a key): never trust what it says.

- `exp` is required by default, so a token that never expires is refused (`required=[]`).
- A token with an `aud` is refused unless the verifier names an audience (or `ignoreAudience`).
- `at=` fixes the time (for tests), `clock=` gives a function; otherwise the system clock.
- Keys named in the token (`jwk`, `jku`, `x5u`, `x5c`) are ignored, never fetched or trusted.

## JWKS

```suraes
let set = jwt.KeySet.parse(text)?              // keys it cannot use are left out; set.skipped says why
let key = set.find("2024-06")                  // Key?
let doc = set.toJwks()?                        // public keys only

// keys from an identity provider, cached, refreshed when a token names an unknown `kid`
let client = jwt.jwksClient("https://auth.example.com/.well-known/jwks.json", ttl: 300.0, minRefresh: 60.0)
let t = client.verify[Claims](verifier, token)?
```

The client keeps the keys for `ttl` seconds, asks again (at most once per `minRefresh` seconds,
so invented `kid`s cannot make a program hammer the issuer) when a token's `kid` is not in
the copy, and keeps using the old copy when a new request fails. It uses `std.http`, so
`https://` works wherever `std.tls` does.

## A refresh-token flow with `web`

The package depends only on `std`; with the `web` package a login and refresh flow is a few
lines (the README is the only place this appears):

```suraes
import pkg.web
import pkg.jwt

// POST /login: check the password, then hand out a short access token and a longer refresh token
fun login(req: web.Request, ctx: Ctx) -> web.Response {
    let user = checkPassword(req) ?? return web.unauthorized()
    let now = jwt.now()
    let access = jwt.sign(Access(sub: user, exp: now + 600), ctx.key, jwt.Alg.es256)?
    let refresh = jwt.sign(Refresh(sub: user, jti: newId(), exp: now + 14 * 86400), ctx.key, jwt.Alg.es256, typ: "refresh+jwt")?
    return web.json(Tokens(access: access, refresh: refresh))
}

// POST /refresh: a refresh token (its own `typ`) buys a new access token, once
fun refresh(req: web.Request, ctx: Ctx) -> web.Response {
    var v = jwt.Verifier(algs: [jwt.Alg.es256], keys: [ctx.key.publicKey()], required: ["exp", "jti"])
    v.typ = "refresh+jwt"
    let t = v.verify[Refresh](req.text()) ?? return web.unauthorized()
    if !ctx.store.useOnce(t.claims.jti) { return web.unauthorized() }     // a stolen token works once
    …
}
```

## Security notes

- **The verifier decides the algorithm**, never the token. `alg: none` is refused unless a
  verifier lists `Alg.none` (and then the signature must be empty); other spellings of it
  (`None`, `NONE`) are unknown algorithms. An RSA key is not an HMAC key, and an EC key cannot
  verify RS256.
- **Strict parsing**: base64url without padding; a header or payload that repeats a key
  (`{"alg":"none","alg":"HS256"}`, also through `\u` escapes) is refused, because two
  parsers read it two ways; limits on the size of the token and the header, and on nesting.
- **Constant-time**: the HMAC comparison is `crypto.equal`. Signing is `std.crypto`'s: RSA
  with the Chinese remainder theorem, constant-time exponentiation (`powSecret`) and blinded
  inputs, the signature checked with the public key before it is returned (a fault cannot
  leak a prime); ECDSA with RFC 6979 nonces (HMAC-DRBG over the key and the hash: no random
  number generator to fail) and a scalar multiplication that takes the same steps for every
  scalar.
- **What is not guaranteed.** `std.crypto` has not been audited against micro-architectural
  side channels (cache lines, speculative execution, power). Secrets stay in memory after use
  (there is no zeroing). Key generation tests candidates with variable-time arithmetic. Where
  this matters (a server signing for strangers on a machine that strangers share), prefer
  HS256 with a secret (HMAC uses `std.crypto`'s hardware SHA-2) or sign elsewhere, and use this
  package to **verify**, which touches only public data.
- Test keys in this repository (`tests/`, `bench/keys`) are for tests only.

## Where the time goes

Signing and verifying are `std.crypto`'s. Against this package on its own big-number code and
the `std.crypto` before 0.4: RS256 signing is 2.9 times faster, ES256 signing 17 times, ES256
verification 12 times and RS256 verification 1.4 times. What would speed things up further, in `std`, not here:

- `std.crypto.ec`: P-384 is still on portable big-number code (P-256 has the kernel).
- JWKS parsing: the P-256 tables could be built on the first verification instead of when the
  key set is read.
- `std.crypto.rsa`: RSA signing remakes the Montgomery contexts of the primes on every call;
  a prepared private key, as `rsa.verifier` is for the public one, would keep them.

## Tests

`suraes test` runs the unit tests, the RFC vectors (RFC 7515 appendix A: HS256 A.1, RS256 A.2
reproduced byte for byte, ES256 A.3, `none` A.5; ES512 A.4 is reported as unsupported;
RFC 7520 sections 3 and 4: RS256, PS384, HS256; RFC 7638's thumbprint; RFC 6979 A.2.5 and A.2.6:
the nonce and the signature for P-256 and P-384 with SHA-256, 384 and 512), tokens made by
PyJWT, golang-jwt and jose that must be accepted, the negative cases (`none`, algorithm
confusion, tampering with every character of a token, malformed base64url and JSON,
oversized tokens, repeated keys, expiry, audience, issuer, `crit`), mutation fuzzing of
tokens, PEM, JWK and JWKS (checked for crashes, hangs and leaks), and the JWKS client against
a mock server in a task. [bench/interop/](bench/interop/) makes suraes, PyJWT, golang-jwt, jose
and jsonwebtoken sign every algorithm and every library verify every token: 275 of 275 cells pass.

## License

Apache 2.0, like suraes.
