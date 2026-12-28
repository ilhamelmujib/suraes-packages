# passkeys

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/passkeys-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-nothing%20else-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Signing in without a password:** a fingerprint, a face or a PIN on the person's own device.
This is the server's part of passkeys (WebAuthn), with the few lines the page needs.

```sh
suraes add passkeys         # or passkeys@0.1.0
```

Needs Suraes 0.7. No other package, no C library and no service.

## Quick start

A site, once:

```suraes
import pkg.passkeys

let site = passkeys.site(id: "example.org", name: "Example", origins: ["https://example.org"])
```

Making a passkey, for a person who is signed in or has just signed up, takes two requests:

```suraes
let start = site.startRegister(passkeys.User(id: user.id, name: user.email))
// 1. keep start.challenge for this browser, and answer with start.options

let made = site.finishRegister(answer, challenge, user.id)?
// 2. keep made.passkey, if none with its id is there yet
```

So does signing in, and nobody types a name:

```suraes
let start = site.startSignIn()
// 1. as above

let known = find(passkeys.idOf(answer) ?? "") ?? return unknown()
let done = site.finishSignIn(answer, challenge, known)?
// 2. keep done.passkey instead of the old one; done.passkey.user has signed in
```

In the page, with `passkeys.SCRIPT` served as a script (`post` sends a text and gives the answer):

```js
await post("/register/finish", await passkeys.register(await post("/register/start")));
await post("/signin/finish", await passkeys.signIn(await post("/signin/start")));
```

[examples/site](examples/site/src/main.sur) is a whole site with [web](../web/): signing up,
signing in and signing out. Start it with `suraes run` and open `http://localhost:8080`.

## What it does

| | |
|---|---|
| `passkeys.site(id, name, origins, verification: , algorithms: , framedBy: , timeout: )` | the site that people sign in to |
| `startRegister(user, has: )`, `finishRegister(answer, challenge, user)` | makes a passkey; `has` keeps an authenticator from making a second one |
| `startSignIn(allow: )`, `finishSignIn(answer, challenge, passkey)` | signs in; with `allow`, only with one of these (a second step, or before something that matters) |
| `passkeys.idOf(answer)` | which passkey to look up |
| `Passkey` | what to keep: a row of a table, or JSON |
| `SignedIn.verified` | whether a fingerprint, a face or a PIN was asked for |
| `PasskeyError` | why not; for your log, not for the person |
| `passkeys.SCRIPT` | the browser's part |

Keys: Ed25519, ES256 and RS256 are offered, and ES384 when you ask for it.

## What is left to you

- **The challenge** is kept on the server for one browser (in its session, or under a cookie as
  in the example), for a few minutes, and is taken away at the first answer, right or wrong. An
  answer can be sent twice otherwise.
- **The id of a site is for ever.** Passkeys made for `example.org` also work on
  `app.example.org`, but not the other way round, and none moves to another domain.
- **`User.id` says nothing about the person**: random bytes or a number of your table, no
  e-mail address. The authenticator shows it to whoever holds it.
- **Another way in.** Let people have more than one passkey, and think of the one who lost
  all of them. `passkey.backedUp` says whether losing the device loses the passkey.
- Passkeys need `https`, or `localhost` while you develop. `127.0.0.1` does not work.

## Good to know

- An authenticator that counts, and counts back, gives `.copied`: somebody may have a copy of
  the key. Passkeys that are synced between devices always say 0, and are not checked for this.
- `verification` is `.preferred`: the person is verified where the device can. Where a passkey
  is all that is asked for, `.required` is stricter, and `SignedIn.verified` tells afterwards.
- No proof of the maker is asked for (attestation), as most sites do. If a packed one comes
  anyway its signature is checked and its certificates are given to you **unchecked**; the
  formats of TPMs, Android, Apple and U2F keys are refused with `.attestation`.
- `Passkey.key` is the COSE key in base64url. Libraries that keep the same bytes, such as
  SimpleWebAuthn, can be left without asking anybody for a new passkey.
- A page in a frame of another site is refused, unless that site is in `framedBy`.

## Checked

Against the [test vectors of the standard](https://www.w3.org/TR/webauthn-3/#sctn-test-vectors)
(15 of them, those it does not support included, which must be refused), and with answers
changed in one place at a time: the challenge, the origin, the site, the flags, the counter,
the key, the signature. The example was run in Chromium 1248 of Playwright with a virtual
authenticator: signing up, out and in, an answer sent twice, and a key that was copied.

**Not done:** it has not been tried by hand with a real phone, a security key, Safari or
Firefox; P-521 and Ed448 keys; checking makers against the FIDO metadata; speed has not been
measured against other libraries.
