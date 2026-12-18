# Changelog

## 0.1.0

First release: JSON Web Tokens (RFC 7519) with JWS (RFC 7515) and JWK/JWKS (RFC 7517, 7518,
7638), in pure suraes over `std.crypto`.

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
