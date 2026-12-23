# Changelog

## Unreleased

- The fields and methods of `OAuthError` and `AuthMethod` that programs use are marked
  `public`. suraes now refuses the use of a private one from another package, so programs
  need this version with the next suraes. No change in behaviour.

## 0.2.0

- **Signing in from an app on a phone (RFC 8252).** `redirectUri` may be an address of the app's
  own, a private-use scheme with a dot and no host (`com.example.app:/signed-in`), beside `https`
  and `http` on this machine. `client.finishLoginAt(req, callbackUrl)` takes the whole address
  the browser came back to, and refuses one that is not the redirect URI. The ui package's
  `ui.browserSession` shows the page and brings that address.
- Google does not accept such an address for an **Android** client ("Custom URI schemes are no
  longer supported on Android"): there the page has to go to an `https` address of a server of
  yours first. An iOS client takes `com.googleusercontent.apps.<id>:/oauth2redirect`.
- The fake provider answers connections side by side (a real browser opens some that it leaves
  silent), can show a page with a link instead of redirecting (`Behavior.page`), and takes any
  address of an app's own for its public client.
- Works with suraes 0.7.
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
