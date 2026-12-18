# jwt

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/jwt-v0.1.0-c9a45c?style=flat-square"></a>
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
suraes add jwt                  # or jwt@0.1.0
```

With suraes 0.3, which cannot add by name yet:
`suraes add jwt --git https://github.com/ilhamelmujib/suraes-packages.git --tag jwt-v0.1.0 --dir jwt`.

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
    let token = jwt.sign(Session(sub="ani", role="editor", exp=jwt.now() + 900), key, jwt.Alg.hs256)?

    let verifier = jwt.Verifier(algs=[jwt.Alg.hs256], keys=[key], leeway=5)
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
best of 5 runs; higher is better). `suraes` is the development compiler (the one the next
release ships) and `suraes 0.3.0` the released one. [bench/](bench/) has the programs and
how to run them, [bench/RESULTS.md](bench/RESULTS.md) the CPU time per operation and the
memory. The libraries are the ones a program in each language would use: `jsonwebtoken` 10
with aws-lc-rs, golang-jwt v5 (Go's own crypto, assembly for P-256), jose 6 and
jsonwebtoken 9 on Node (OpenSSL) and PyJWT 2 with `cryptography` (OpenSSL).

<!-- bench:start -->

(run `bench/run.py --readme`)

<!-- bench:end -->

**Where suraes does not win, and why.** The big-number code is suraes, not assembly:
RSA and ECDSA are slower than libraries that call OpenSSL, aws-lc or Go's hand-written P-256.
RSA verification is about 2 to 6 times slower and signing about 2 to 5 times; ECDSA, which
`std.crypto.ec` does with a constant-time ladder and no precomputed tables, is 50 to
100 times slower. `bench/RESULTS.md` and [Where the time goes](#where-the-time-goes) say what
would change that. The HMAC rows are limited by `std.crypto.hmac` (a few microseconds a call
for a small message), and the JWKS row builds, for each key, what it needs to verify with
(Montgomery contexts, the curve) and checks that the point is on the curve; the other libraries
do that on first use or not at all.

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
let curve = jwt.generateEc("P-256", kid="2024-06")?

rsa.toJwk()?                  // the public JWK; toJwk(includePrivate=true) adds the private members
rsa.toPem(includePrivate=true)?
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
let token = jwt.sign(claims, key, jwt.Alg.rs256, kid="2024-06", typ="JWT", headers=["x-env": json.Value.str("prod")])?

var v = jwt.Verifier(algs=[jwt.Alg.rs256, jwt.Alg.es256], keys=jwkSet.keys)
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
let client = jwt.jwksClient("https://auth.example.com/.well-known/jwks.json", ttl=300.0, minRefresh=60.0)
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
    let access = jwt.sign(Access(sub=user, exp=now + 600), ctx.key, jwt.Alg.es256)?
    let refresh = jwt.sign(Refresh(sub=user, jti=newId(), exp=now + 14 * 86400), ctx.key, jwt.Alg.es256, typ="refresh+jwt")?
    return web.json(Tokens(access=access, refresh=refresh))
}

// POST /refresh: a refresh token (its own `typ`) buys a new access token, once
fun refresh(req: web.Request, ctx: Ctx) -> web.Response {
    var v = jwt.Verifier(algs=[jwt.Alg.es256], keys=[ctx.key.publicKey()], required=["exp", "jti"])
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
- **Constant-time**: the HMAC comparison is `crypto.equal`. The RSA exponentiation (CRT, 4-bit
  windows, the table read in full on every step, the products and selections made with bit
  masks, not branches) does the same work whatever the key; the inputs are blinded
  (`m r^e`, then `r^-1`), with a fresh `r` for each prime, and the signature is checked with
  the public key before it is returned, so a fault cannot leak a prime. ECDSA signing uses
  RFC 6979 nonces (HMAC-DRBG over the key and the hash: no random number generator to fail) and
  `std.crypto.ec`'s Montgomery ladder (the same steps for every scalar, complete formulas).
- **What is not guaranteed.** The big-number code is plain suraes compiled to machine code,
  not assembly written for constant time, and it has not been audited against
  micro-architectural side channels (cache lines, speculative execution, power). The compiler
  may turn a comparison into a branch, so the code uses bit operations for carries, and the
  disassembly of the product was checked once; a new compiler version may change that.
  Secrets stay in memory after use (there is no zeroing). Key generation tests candidates
  with variable-time arithmetic. Where this matters (a server signing for strangers on a
  machine that strangers share), prefer HS256 with a secret (HMAC uses `std.crypto`'s hardware
  SHA-2) or sign elsewhere, and use this package to **verify**, which touches only public data.
- Test keys in this repository (`tests/`, `bench/keys`) are for tests only.

## Where the time goes

Profiled with `sample` and Time Profiler: more than 95% of an RSA signature is the Montgomery
product (`mulTo`, 0.7 µs for 1024 bits). The package has its own Montgomery context (std's
builds it with bit-by-bit doublings, 0.7 ms for a 2048-bit modulus; this one in 40 µs, and a
key keeps it), CRT, blinding with a binary-Euclid inverse, and windowed exponentiation. What
would speed things up, in `std`, not here:

- `std.crypto.ec`: a fixed-base table for `k * G` (sign, and half of verify), a windowed or
  wNAF `k * P`, and `Pt` arithmetic that does not allocate a list per field operation; the
  ladder allocates about 60 lists per step. Expected: 10 to 30 times for ES256/ES384.
- `std.crypto.bn.mul`: it allocates two lists per product and uses the same carry
  formulas as here; a `mulInto(inout t, …)` and squaring that skips the symmetric half would
  save a third of RSA time.
- `std.crypto.hmac`: 1.5 µs for a short message where the compression function takes 0.1 µs:
  a keyed state that is made once per key (`crypto.hmacKey(key)`) would make HS256 2 to 3
  times faster.
- Compiler: `if a.lt_u(b) { 1 } else { 0 }` becomes a branch in some places; an intrinsic
  for add-with-carry (`adc`) would remove the carry formulas (5 operations each).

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
