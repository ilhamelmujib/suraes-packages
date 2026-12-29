# Changelog

## Unreleased

- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.
- Reading a key set (JWKS) takes about a third of the cycles it did: the document is scanned once
  and the keys are read where they stand in it, without a tree of JSON values. The check that an
  EC key is a point of its curve takes about half the cycles.
- Verifying a token takes fewer cycles: the scan of the claims works on local variables, 8
  bytes of a text at a time, and no list of names is made for each token.
- An RSA key whose exponent is empty is refused as an invalid key (it stopped the program, so
  a key set could stop the program that read it).
- A registered claim or header whose name is written with escapes (`"\u0065xp"`) is read as the
  name it stands for: such an `exp` was taken as absent.

## 0.2.0

- The fields and methods of `Alg`, `Key`, `KeySet` and `JwtError` that programs use are marked
  `public`. Suraes now refuses the use of a private one from another package, so programs
  need this version with Suraes 0.7. No change in behaviour.
- Needs Suraes 0.7 (`std.crypto.ec.Verifier`); 0.1.3 is the version for Suraes 0.4 to 0.6.
- ES256 verification 2.4 times faster (about 15 µs, ahead of Rust's jsonwebtoken and Go's
  golang-jwt): an EC key keeps a prepared verifier (`std.crypto.ec.verifier`), made when the
  key is read, which also does the on-curve check. A key whose `point` is changed afterwards
  is verified as before.
- Reading a key set (JWKS) is about 8 times faster: what a key needs only to verify (the
  Montgomery context of an RSA modulus, the tables of an EC point) is made by the first
  verification, once per key and shared by its copies, not when the key is read. The point of
  an EC key is still checked to be on its curve when it is read. In the package's own modules:
  `ecdsa.Group.curve` is now a method (`curve()`), and `rsasign.signPkcs1` and `signPss` no
  longer take the public context.
- An RSA key with an empty modulus is refused as an invalid key (it stopped the program).
- Faster verification: a token whose header is the one `sign` writes (`alg` and `typ`
  JWT) for an accepted algorithm skips decoding and parsing the header; the dots are
  found 8 bytes at a time; the JSON scanner reads the bytes in place, keeps the keys of
  all objects in one list and compares names as packed words; and the keys are tried
  without copying them into a list of candidates. HS256 verify: about 1.7 µs, as fast as
  Go's golang-jwt (with the faster `json.decode` and `hmacWith` of Suraes 0.7).

## 0.1.3

- Works with Suraes 0.6 too (`suraes = ">=0.4, <0.7"`). No change in the code.

## 0.1.2

- Works with Suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.1.1

- Base64url and PEM line breaking now use `std.base64` (Suraes 0.4) instead of the package's own codec; `jwt/b64` keeps its functions and the same strictness (no padding, no `+` `/`, no whitespace, zero spare bits). No behaviour change; HS256 verify about 2% faster.

## 0.1.0

First release: JSON Web Tokens (RFC 7519) with JWS (RFC 7515) and JWK/JWKS (RFC 7517, 7518,
7638), in pure Suraes over `std.crypto`.

- Algorithms: HS256/384/512, RS256/384/512, PS256/384/512, ES256 and ES384, signing and
  verifying; `none` only when a verifier lists it. EdDSA and ES512 are not there yet.
- Keys: HMAC secrets (length checked per algorithm), RSA and EC keys from PEM/DER (PKCS #1,
  PKCS #8, SEC 1, SPKI, certificates) and JWK, JWK export, thumbprints, JWKS sets by `kid`,
  RSA (2048+) and EC key generation. A key belongs to one family for good.
- Tokens: `sign` with a `@derive(Json)` struct or a map; `Verifier` with an algorithm
  allow-list, `exp`/`nbf`/`iat` with leeway and a clock, `iss`, `aud`, `sub`, required claims,
  `maxAge`, `typ`/`cty`, `crit`, size limits, strict base64url, repeated JSON keys refused;
  typed errors.
- `JwksClient`: keys fetched from a URL, cached, refreshed on an unknown `kid` (rate limited).
- Signing and verifying with RSA and ECDSA are `std.crypto`'s (`rsa.signPkcs1`, `signPss`,
  `verifyPkcs1`, `verifyPss`, `ec.sign`, `ec.verify`), so the package needs Suraes 0.4.
- An HMAC key keeps its states for SHA-256, SHA-384 and SHA-512 (`crypto.hmacKey`), made
  when the key is made: HS256 signing 1.76 → 1.42 µs.
- An RSA key keeps std's verifier (`rsa.verifier`, its Montgomery context) instead of a
  context of its own: RS256 verify 40 → 29 µs, PS256 32 → 21 µs, a JWKS parsed in 77 µs
  instead of 134.
