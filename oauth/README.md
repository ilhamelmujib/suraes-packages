# oauth

<p>
  <a href="CHANGELOG.md"><img alt="version 0.2.0" src="https://img.shields.io/badge/oauth-v0.2.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="specs" src="https://img.shields.io/badge/RFC-6749%20%C2%B7%207636%20%C2%B7%208628%20%C2%B7%207009%20%C2%B7%207662-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**OAuth 2.0 and OpenID Connect for Suraes, the client side: the authorization code flow with
PKCE, client credentials, refresh tokens, the device flow, revocation and introspection;
discovery, a key cache that follows key rotation, and ID token validation.** Pure Suraes on
`std` and the [`jwt`](../jwt/) package: no OpenSSL, no C library. State, nonce and PKCE are on
by default, `alg: none` is not accepted anywhere, and every address must be `https`.

The package is called `oauth`, not `oidc`, because most of it is plain OAuth 2.0 (GitHub and
other providers without ID tokens work with explicit endpoints), and OpenID Connect is the
layer you get when you give it an `issuer`.

## Install

```sh
suraes add oauth                # or oauth@0.2.0
```

It needs Suraes 0.7 and brings the `jwt` package with it (ID tokens are checked by
`jwt`'s verifier).

## Quick start: sign in with a provider

```suraes
import pkg.oauth
import pkg.web

fun main() -> Result[(), Error] {
    // reads https://idp.example/.well-known/openid-configuration, checks that it is that issuer's
    let client = oauth.connect("https://idp.example", "my-client-id", clientSecret: "…",
        redirectUri: "https://app.example/callback", scopes: ["openid", "profile", "email"])?

    var app = web.App()
    app.get("/login") { req ->
        let login = client.authRequest()?          // state, nonce, PKCE verifier: new every time
        save(req, login)                           // on the server, tied to this browser
        ok(web.redirect(login.url))
    }
    app.get("/callback") { req ->
        let login = take(req)                      // the one saved for this browser, once
        // state, error, iss, code → tokens (with the verifier), the ID token checked
        let token = client.finishLogin(login, req.rawQuery)?
        let me = token.id ?? return err(req.fail(400, "no ID token"))
        ok(web.text("hello {me.string("name")} ({me.subject})"))
    }
    app.listen("127.0.0.1:8080")
}
```

[`examples/web_login`](examples/web_login/src/main.sur) is the whole thing with the `web` package:
the pending logins keyed by a cookie, a session cookie after the login (a new id, never one the
browser brought), a logout that is a `POST`. It runs by itself against the package's fake
provider when no issuer is set, and signs in. The other examples:
[`client_credentials.sur`](examples/client_credentials.sur) (a service calling an API, four
tasks, one token request), [`device_flow.sur`](examples/device_flow.sur) (a command-line tool
that shows a code) and [`refresh_and_userinfo.sur`](examples/refresh_and_userinfo.sur).

### From an app on a phone

The page opens in the system's browser and comes back to an address of the app's own (RFC 8252);
the app is a public client, without a secret, and PKCE protects the code:

```suraes
let client = oauth.connect(oauth.googleIssuer(), clientId, redirectUri: "com.googleusercontent.apps.…:/oauth2redirect",
    scopes: ["openid", "email", "profile"])?
let login = client.authRequest(oauth.AuthOptions(prompt: "select_account"))?
ui.browserSession(login.url, client.config.redirectUri) { r ->       // the ui package
    if let .done(url) = r {
        ui.background({ client.finishLoginAt(login, url) }, { token -> signedIn(token) })
    }
}
```

`connect` and `finishLoginAt` use the network: run them in the background. Google takes such an
address for iOS clients only; for Android, have it send the user to an `https` page of your
server, which exchanges the code there and sends the app a one-time code of its own.

## What it does

| | | |
|---|---|---|
| Authorization code with PKCE | `client.authRequest(options)` → `AuthRequest{url, state, nonce, verifier}`; `client.callbackCode(req, query)`; `client.exchange(code, verifier: …, nonce: …)`; `client.finishLogin(req, query)` does both | RFC 6749 §4.1, RFC 7636, RFC 9207 |
| Client credentials | `client.clientCredentials(scopes: …, extra: [("audience", …)])` | RFC 6749 §4.4 |
| Refresh | `client.refresh(refreshToken)`; keeps the old refresh token when the server sends none | RFC 6749 §6 |
| A token that renews itself | `oauth.refreshing(client, token)` and `oauth.serviceAccount(client)` → `TokenSource`: `token()`, `headers()`, `request(method, url)` (renews once on a `401`) | one refresh in flight |
| Device flow | `client.deviceAuthorize()` → `DeviceAuth`; `client.pollDevice(auth)` (interval, `slow_down`, expiry) or `pollOnce` | RFC 8628 |
| Revocation, introspection | `client.revoke(token, hint: …)`, `client.introspect(token, hint: …)` → `Introspection` | RFC 7009, RFC 7662 |
| Client authentication | `AuthMethod.basic` (default with a secret), `.post`, `.privateKeyJwt` (with `clientKey`), `.none` (public client) | RFC 6749 §2.3, RFC 7523 |
| Discovery | `oauth.discover(issuer)` → `Provider` (endpoints, algorithms, advertised PKCE and auth methods); `oauth.connect(issuer, clientId, …)` does that and makes the client; `discover(issuer, oauthMetadata: true)` reads RFC 8414 | OIDC Discovery 1.0, RFC 8414 |
| ID tokens | `client.verifyIdToken(raw, nonce: …, accessToken: …, maxAge: …)` → `IdToken`; done for you by `exchange` and `finishLogin`, which put the result in `token.id` | OIDC Core §3.1.3.7 |
| Userinfo | `client.userInfo(accessToken, subject: idToken.subject)` | OIDC Core §5.3 |
| Logout | `client.logoutUrl(idTokenHint: …, postLogoutRedirect: …)` | RP-Initiated Logout |
| Resource server helpers | `oauth.bearerFromHeader(header)`, `oauth.challengeParam(wwwAuthenticate, "error")` | RFC 6750 |
| Plain OAuth 2.0 | fill `Endpoints(authorization: …, token: …)` yourself; `oauth.githubEndpoints()` is one | |
| Presets (data only) | `googleIssuer()`, `appleIssuer()`, `gitlabIssuer()`, `microsoftIssuer(tenant)`, `keycloakIssuer(base, realm)`, `oktaIssuer(domain)`, `auth0Issuer(domain)` | addresses, nothing else |

### The pieces

```suraes
var cfg = oauth.Config(clientId: "…", clientSecret: "…", redirectUri: "https://app.example/cb",
    scopes=["openid", "email"], endpoints: oauth.Endpoints(issuer: …, authorization: …, token: …, jwks: …))
cfg.authMethod = some(oauth.AuthMethod.post)      // default: basic with a secret, none without
cfg.leeway = 60                                   // seconds of clock difference for ID tokens
cfg.idTokenAlgs = [jwt.Alg.rs256, jwt.Alg.es256]  // default: what the provider says it uses, else RS256
cfg.jwksTtl = 3600.0                              // keep the keys this long
cfg.jwksMinRefresh = 60.0                         // refetch for an unknown kid at most this often
let client = oauth.newClient(cfg)?                // checks the configuration; no network yet
```

- A `Token` has `accessToken`, `tokenType`, `refreshToken`, `idToken` (the raw text), `id` (the
  **checked** `IdToken`, or nil), `scopes`, `expiresAt` (0 when the server gave no `expires_in`),
  `extra` (the other members of the answer). `token.isExpired(leeway: 10)`,
  `token.authorization()` (`Bearer …`), `token.headers()`, `token.redacted()`.
- An `AuthRequest` is `Json`: store it as text if you like. It holds the PKCE verifier and
  the nonce, so keep it on the server, not in a cookie the browser can read.
- A `form_post` callback is the same: pass the body of the POST to `finishLogin` instead of the
  query string.
- `AuthOptions` has `scopes`, `pkce`, `nonce`, `prompt`, `loginHint`, `maxAge`, `acrValues`,
  `idTokenHint` and `extra` (`access_type=offline`, `hd=…`); `extra` cannot replace `state`,
  `redirect_uri`, `nonce`, `scope`, `client_id`, `response_type` or the PKCE parameters.

## Errors

Every call that can fail returns `Result[…, OAuthError]`. `?` in a `main` that returns
`Result[(), Error]` passes it on.

| | |
|---|---|
| the server's, one case for each code | `invalidRequest`, `invalidClient`, `invalidGrant`, `unauthorizedClient`, `unsupportedGrantType`, `invalidScope`, `accessDenied`, `unsupportedResponseType`, `serverError`, `temporarilyUnavailable`, `authorizationPending`, `slowDown`, `expiredToken`, `invalidToken`, `insufficientScope`, `unsupportedTokenType`; any other code is `other(code, details)` (`login_required`, …). The details are a `ServerError`: HTTP status, `error_description`, `error_uri`, `WWW-Authenticate` |
| transport | `transport(message)`, `timeout(message)`, `badResponse(message)` (not JSON, no `access_token`, too large, a redirect) |
| the callback | `stateMismatch`, `badCallback`, `issuerMismatch` |
| validation | `invalidIdToken(jwt.JwtError)` (signature, `iss`, `aud`, `exp`, unknown `kid`, …), `idTokenClaim(message)` (`azp`, `at_hash`, `auth_time`, no `sub`), `nonceMismatch` |
| yours | `config(message)`, `discovery(message)`, `noRefreshToken` |

`e.kind()` names the case (`"invalidGrant"`), `e.code()` is the RFC code (`"invalid_grant"`),
`e.details()` the server's details, `e.isRetryable()` (transport, timeout, `server_error`,
`temporarily_unavailable`, `slow_down`), `e.needsNewLogin()` (`invalid_grant`, `invalid_client`:
send the user through the login again), `e.message()` (starts with `oauth:`, never holds a
token, a code or a secret).

## Security

What the package checks, so you do not have to remember to:

- **`state`**: 32 random bytes, a new one for every request, compared in constant time; a callback
  without one, with two, or with another is refused before anything is sent to the server.
  The login can be finished once only if you take the `AuthRequest` out of your store when you
  use it (the example does).
- **`nonce`** (OpenID Connect): 32 random bytes, must be in the ID token and equal; when a nonce was
  sent, a token answer without an ID token is refused.
- **PKCE** `S256` on by default, a 256-bit verifier that is sent only to the token endpoint.
- **ID tokens**: the algorithm must be one the client lists (asymmetric only: `none`, `HS*` and
  anything a discovery document adds are never accepted; the `jwt` verifier binds each key to its
  own algorithm family, so a public key cannot be passed off as an HMAC secret), `iss` exactly the
  issuer, `aud` contains the client id, `azp` is the client when present and required when there are
  several audiences, `exp`/`nbf`/`iat` with a leeway, `iat`, `sub` and `exp` required, `at_hash`
  when the token has one, `auth_time` when you ask for `maxAge`.
- **Keys**: fetched from `jwks_uri` once, kept for the TTL, refetched when a token names a `kid`
  the copy does not have, but at most once per `jwksMinRefresh` (so invented `kid`s cost the
  server one request a minute, not one a token); tasks that find the copy stale together make
  one request; when the server is down the old copy is used. A key set over 1 MiB, or with no usable
  key, is refused.
- **Addresses**: every endpoint, the issuer, `jwks_uri` and the redirect URI must be `https`
  (`http` only for `localhost`, `127.0.0.0/8`, `::1`), without a user name; a redirect URI has no
  fragment and no `*`. Endpoints found by discovery are checked the same way, and the document's
  `issuer` must be exactly the string you asked for.
- **Redirect URI**: the one in `Config` is sent in both requests, byte for byte (servers
  compare exactly); `client.matchesRedirect(url)` checks an incoming callback URL against it.
- **No redirect is followed** by the package's own HTTP client. `std.http` follows them and
  forwards every header, the `Authorization` with the client secret included, to wherever the
  `Location` says, even to plain `http`. Here a `3xx` from a token endpoint is a `badResponse`.
- **Limits**: answers are read up to 1 MiB (`maxBody`), within a total timeout; header names and values
  with line breaks are refused.
- **Secrets are not logged**: the package prints nothing; error messages hold no token, code,
  verifier or secret, and not the body of an answer; `Token.redacted()` is the printable form.
  The client secret goes in the `Authorization` header (form-encoded first, RFC 6749 §2.3.1), not in
  the URL.
- **`iss` of the callback** (RFC 9207) is checked when present, and required when the server says it
  sends it (`oauth.connect` and `fromProvider` read that from the metadata).
- **Userinfo** with `subject=` refuses an answer about another user than the ID token's.

What it does not do for you:

- Put the `AuthRequest` where only this browser can finish it (a server-side table keyed by a
  random cookie, as the example does): that is what makes the `state` mean something.
- Cookies, CSRF on your own forms, XSS, session lifetime, storing refresh tokens safely.
- Choose which issuers are acceptable. Discovery fetches `issuer/.well-known/…`; do not pass it an
  address a user typed (server-side request forgery). For a multi-tenant app list the issuers you accept.
- The `common` and `organizations` endpoints of Microsoft: their ID tokens carry the issuer of the
  user's own tenant, which does not match the document. Name one tenant, or check `iss` yourself.
- `std.crypto` side channels: see the [`jwt`](../jwt/#security-notes) notes. Verification touches
  public data only.

## Benchmarks

ID token validation with the key set cached, tokens a second (one thread / four threads, best of
three 2-second rounds; Apple M5, macOS 26; higher is better). [bench/](bench/) has the programs.

<!-- bench:start -->

| Token | Suraes `oauth` | go-oidc 3.14 (Go) | `openidconnect` 4.1 (Rust) |
|---|---:|---:|---:|
| RS256, 1 thread | **46,503** | 35,193 | 11,096 |
| RS256, 4 threads | **119,107** | 74,899 | 24,478 |
| ES256, 1 thread | **53,503** | 25,600 | 9,656 |
| ES256, 4 threads | **165,205** | 61,177 | 24,587 |

<!-- bench:end -->

Suraes is ahead on both algorithms. The signature checks are `std.crypto`'s: for RS256,
`rsa.verifier`'s Montgomery context, and for ES256 the P-256 kernel of `std.crypto.ec` with a
prepared key (the `jwt` package keeps `ec.verifier`'s tables of multiples of each EC key of
the set, so a check does a quarter of the doublings). The validation around the signature
costs about 2 µs a token. Other differences in what each does: go-oidc leaves the nonce to the
caller and openidconnect does not fetch or cache keys (here the key cache is part of the
number, and the key set was fetched once).

## Limits

- The server side (being an authorization server) is not here, only the fake one for tests.
- Not supported: the implicit and hybrid flows, the resource owner password grant (removed in OAuth
  2.1), JWE (encrypted ID tokens and userinfo), signed userinfo and introspection answers
  (`application/jwt`), `request` objects and PAR, DPoP and mTLS-bound tokens, dynamic client
  registration, back-channel and front-channel logout, ID tokens signed with the client secret
  (`HS*`), `EdDSA` and `ES512` (`jwt` does not have them).
- `private_key_jwt` signs with RS*, PS* and ES256/384; the assertion's `aud` is the token endpoint
  (`assertionAudience` changes it).
- The HTTP client is HTTP/1.1, one connection for each request (no keep-alive, no proxy from the
  environment). Token endpoints are called a few times an hour per user, so this does not show.
- A server that sends a `Content-Type` of `text/plain` with a JSON body is read as JSON; one that
  sends HTML with a `200` is a `badResponse`.

## Testing

`suraes test` runs 58 tests against a fake authorization server (`pkg.oauth.fakeprovider`: discovery,
JWKS, authorize, token, userinfo, revocation, introspection and the device flow on a local socket,
ID tokens signed with a key it makes, checking PKCE, the redirect URI, the single use of a code and
the client's credentials). They cover every flow; every client authentication method; each error
code; the callback (forged, repeated, missing and doubled `state`, an error, a mixed-up `iss`);
every way an ID token can be wrong (`iss`, `aud`, `azp`, `exp`, `nbf`, `iat`, missing claims, nonce,
`at_hash`, `max_age`, a bad signature, `alg: none`, an HS256 token, a flipped signature
character, garbage); keys fetched once, a rotation followed with one new fetch, ten invented `kid`s
costing no fetch, eight tasks sharing one key fetch, twelve sharing one refresh; the HTTP client against
malformed, oversized and chunked answers and a redirect; and the checks on addresses.

`tests/live_test.sur` runs 4 more against a real server when `OAUTH_LIVE_ISSUER` names one, and
does nothing without it:

```sh
docker run -d --name suraes-oauth-mock -p 127.0.0.1:18480:8080 \
    -e JSON_CONFIG='{"interactiveLogin":false}' ghcr.io/navikt/mock-oauth2-server:2.1.10
OAUTH_LIVE_ISSUER=http://localhost:18480/default suraes test tests/live_test.sur
```

The fake server is public so a program that logs in with this package can test itself without
a network: `import pkg.oauth.fakeprovider`, `fakeprovider.withFake({ f -> … })`, `f.setSpec(IdSpec(…))`
to make its next ID tokens wrong in one way, `f.setBehavior(Behavior(…))`. It checks what a
real server checks and listens on 127.0.0.1 only.

## License

Apache 2.0, like Suraes.
