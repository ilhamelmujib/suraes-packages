# Changelog

## 0.1.1

Not released yet.

- The CBOR is read by the [`cbor`](../cbor) package.

## 0.1.0

The first version.

- `site(…)` with `startRegister`, `finishRegister`, `startSignIn` and `finishSignIn`: the checks
  of WebAuthn Level 3 for new passkeys (§7.1) and sign-ins (§7.2).
- Keys: Ed25519, ES256, ES384, RS256. Attestation: none, and packed (its certificates are given
  back unchecked).
- `SCRIPT`, the few lines of JavaScript the page needs.
- A site to start from, in `examples/site`.
