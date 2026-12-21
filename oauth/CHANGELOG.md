# Changelog

## Unreleased

- ES256 ID tokens are checked about 15 times faster (ahead of go-oidc), through the `jwt`
  package's prepared EC keys. No change in this package's code.

## 0.1.0

First release: OAuth 2.0 and OpenID Connect for the client side, in pure suraes on `std` and
the `jwt` package.

- Authorization code flow with PKCE (`S256`, RFC 7636), `state` and `nonce` from the system's
  generator and compared in constant time, `iss` of the callback checked (RFC 9207).
- Client credentials, refresh tokens (one refresh in flight, however many tasks ask), the
  device authorization grant (RFC 8628), revocation (RFC 7009), introspection (RFC 7662).
- Client authentication: `client_secret_basic`, `client_secret_post`, `private_key_jwt` and
  public clients (`none`).
- OpenID Connect: discovery (and RFC 8414 metadata), a key cache that refetches when a token
  names an unknown `kid` (at most once a minute), ID token validation (signature, `iss`,
  `aud`, `azp`, `exp`, `nbf`, `iat`, `nonce`, `at_hash`, `auth_time`), userinfo, logout URL.
- Errors as one enum with a case for every RFC error code and for transport, protocol and
  validation failures.
- Plain OAuth 2.0 providers by explicit endpoints (GitHub's quirks handled: form-encoded
  answers, errors in a `200`).
- An HTTP client of its own that never follows a redirect, checks every address (`https`,
  or `http` to localhost), limits the answer, and refuses header injection.
- A fake authorization server for tests (`pkg.oauth.fakeprovider`).
- Examples: a web login with the `web` package, client credentials, the device flow,
  refresh and userinfo. Benchmarks against go-oidc and the Rust `openidconnect` crate.
