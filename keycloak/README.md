# keycloak

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/keycloak-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Who is this, and what may they do?** Checks the tokens of Keycloak without asking it each time, signs people in and out, and keeps users, groups, roles and apps the way you say. It names the traps that Keycloak passes over in silence.

```sh
suraes add keycloak           # or keycloak@0.1.0
```

Needs Suraes 0.7.

```suraes
import pkg.keycloak

let shop = keycloak.connect("https://id.example.com", "shop", "orders")?

let who = shop.check(request.header("authorization"))?
if who.has("seller") {
    print("hello, {who.name}")
}
```

## Checking a token

`check` takes the header `Authorization`, or the token alone, and gives a `Person`: `id`, `username`, `name`, `email`, `groups`, `app`, `session`, `claims`. The keys of the realm are fetched once and kept, so a check is a matter of microseconds: 52 to 116 on a busy laptop, with RS256.

| | |
|---|---|
| `who.has("seller")` | a role of the realm |
| `who.has("edit", of: "orders")` | a role of an app |
| `who.isIn("/staff")` | a group, or one below it |
| `who.may("email")` | a scope |
| `who.isService()` | an app with its own account, and no person |

It refuses a token of another realm, for another app, an ID token or a refresh token in place of an access token, one bound to a key, and any whose signature is not good. The error says which; `e.isToken()` means: answer 401.

**Whom is a token for?** Without `audience:`, for this app: it is in `aud`, or got the token itself. When the page `web` calls the server `orders`, its tokens have to say so: `App(id: "web", audiences: ["orders"])`.

A token stays good until it ends, some minutes, even if the person was signed out meanwhile. `isActive(token)` asks Keycloak each time.

## Signing in and out

```suraes
let web = keycloak.connect("https://id.example.com", "shop", "web", secret: secret)?
let login = web.login("https://shop.example.com/back")?

let go = login.authRequest()?                      // keep it in the session, send the browser to go.url
let token = login.finishLogin(go, request.rawQuery)?
let who = web.check(token.accessToken)?
```

`login` gives the client of the package [`oauth`](../oauth), set up for the realm: PKCE, `refresh`, `logoutUrl` and the rest are described there.

When somebody signs out, Keycloak posts a notice to the address `App.goodbye`. Read it, and end your session:

```suraes
let bye = web.goodbye(form["logout_token"])?       // bye.user, bye.session
```

## Calling another server

`token()` is a token for the app's own account. It is kept, and renewed in time.

## Users

```suraes
let shop = keycloak.connect("https://id.example.com", "shop", "admin-tool", secret: secret)?

let ann = shop.save(User(username: "ann", email: "ann@example.com", firstName: "Ann"), password: "…", isTemporary: true)?
shop.grant(ann.id, ["seller"])?
shop.join(ann.id, "/staff/berlin")?
```

| | |
|---|---|
| `user(name)`, `userByEmail`, `userById` | one, or nil |
| `eachUser(search:, attributes:)` | all, page by page |
| `save(user)` | makes or changes one; twice is once |
| `setPassword`, `mail(user, actions)` | a new password; a mail to choose one |
| `sessions`, `signOut`, `endSession` | where somebody is signed in |
| `roles`, `grant`, `revoke`, `setRoles` | with `of:` for the roles of an app |
| `groups`, `join`, `leave`, `eachMember`, `makeGroup`, `grantGroup` | groups by their paths |

**`save` loses nothing.** A user that you read and changed is written as it is. One without an id only adds: what you leave out stays, and nobody who was blocked is let in again.

**Attributes have to be declared**, once: `declare(["badge"])`. Otherwise Keycloak answers that all is well and drops them; here that is an error with their names.

## Apps, and a realm from nothing

```suraes
shop.make()?                                       // the realm itself
shop.makeRole("seller")?
shop.saveApp(App(id: "orders", hasLogin: false))?
shop.saveApp(App(id: "web", redirects: ["https://shop.example.com/back"], audiences: ["orders"], tellsGroups: true))?
```

All of it can run at every start. [`examples/setup.sur`](examples/setup.sur) sets up a whole shop.

**An app that manages the realm** needs an account, roles, and since Keycloak 26.8.2 also the client scope `kc-admin-api`. Without that scope Keycloak only answers 401. An administrator gives it all:

```suraes
let boss = keycloak.connect("https://id.example.com", "shop", "admin-cli", username: "admin", password: password)?
boss.saveApp(App(id: "admin-tool", hasLogin: false, hasAccount: true))?
boss.letManage("admin-tool", ["manage-users"])?
```

## Everything else

`call`, `read` and `each` take any path of [the admin API](https://www.keycloak.org/docs-api/latest/rest-api/index.html) below the realm: `shop.each("/events") { … }?`

## Good to know

- In a cluster, `through: "http://keycloak:8080", isPlain: true` sends this program's requests there, while tokens and browsers keep the public address. `login` never uses plain http for that.
- What may be done twice is sent again when an answer is lost, for up to `patience` seconds (30). `mail`, `newSecret` and `call` are never sent twice.
- Two programs that `save` the same user at the same moment: the later one wins, as Keycloak has no way to notice.
- A group with a `/` in its name cannot be found by its path.
- Realms that sign with EdDSA are not supported yet, nor are DPoP and certificates bound to a token.
- A certificate of your own (`roots:`) counts for everything but the client of `login`.

## How it was checked

**With the real Keycloak**, versions 26.8.4 and 25.0.6, on ARM and x86-64: a login through its own page, the notice of a logout, a service account before and after `letManage`, 240 users made by eight tasks at once, roles, groups and apps. `sh tests/server.sh` does it again.

A server of our own signs false tokens, loses answers and goes away in the middle.

**Not tried:** Keycloak behind a load balancer or with several nodes, users from LDAP, a real mail server, and https with a certificate of your own.

## Trademarks

This is an independent client for [Keycloak](https://www.keycloak.org/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by the Keycloak project. Keycloak is a trademark of The Linux Foundation.
