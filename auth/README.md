# auth

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/auth-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-no%20service-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Signing in with a password and a second step:** passwords stored with Argon2id, the six digits of authenticator apps, and codes on paper for when the
phone is gone. No service, no C library, no other package.

```sh
suraes add auth         # or auth@0.1.0
```

Needs Suraes 0.7. For signing in without a password see [passkeys](../passkeys), with Google or GitHub [oauth](../oauth), and for tokens [jwt](../jwt); [session](../session) remembers who is signed in.

## Passwords

```suraes
import pkg.auth

fun main() {
    let stored = auth.hash("correct horse")     // $argon2id$v=19$m=19456,t=2,p=1$…
    let found = auth.check("correct horse", stored)
    print("{found.matches} {found.renew}")      // true false
}
```

- Give `check` a `nil` when there is no such account. It then takes as long as for a wrong password, and nobody can find out by the clock who has one.
- `renew` says that the password is right and its hash is out of date: store a new one from `hash`. Hashes of `crypto.hashPassword` in the standard
  library are read too, and renewed like this, one sign-in at a time.
- The hash has the form that other Argon2 libraries read and write, so accounts can move here and away.
- `é` typed on two keyboards can be two different texts. They are the same password here.

`Cost(memory: , passes: , lanes: )` sets the work. The default, 19 MiB and two passes, is the least that OWASP recommends. Each check that runs needs that much
memory, so limit how often somebody can try, with [ratelimit](../ratelimit) for example.

## Authenticator apps

```suraes
// setting up: show the link as a QR code, and store the secret once a first code was right
let secret = auth.newSecret()
let link = auth.setupLink(secret, account: "ayu@example.com", issuer: "Tidewater")

// signing in
if let some(used) = auth.checkCode(user.secret, typed, after: user.lastCode) {
    // store `used` as the account's lastCode
}
```

A code is good once: `checkCode` gives a number to store, and refuses that code and older ones when it gets the number back as `after`. Store it in one step
(`update … where last_code < $1`), so that two requests at the same moment cannot both use a code. Clocks may differ by half a minute.

There are only a million codes: limit the tries here above all.

## Codes on paper

```suraes
let r = auth.recoveryCodes()          // ten, such as k7f3-9mqd-x2hw-4t8c
// show r.codes once; store r.stored, their hashes
if let some(i) = auth.checkRecovery(typed, user.recovery) {
    // right: take number i out of the stored ones
}
```

[examples/signin.sur](examples/signin.sur) goes through all of it.

## Limits

- It keeps no accounts and no sessions, and sends no mails: storing is up to your program.
- No bcrypt and no scrypt: hashes of these are not read.
- No check against lists of stolen passwords.
- **Slower than the C library**: on a busy M-series Mac a hash took about 60 ms of processor time, and libargon2 35 ms. Lanes are worked on one after the other.

## How it was checked

The examples of RFC 9106 (Argon2), RFC 7693 (BLAKE2) and RFC 6238 (the codes); 300 hashes of random passwords and costs from libargon2 were read here,
and 300 from here by libargon2. No app on a phone has scanned a link from here yet, and nobody else has reviewed the code.

## Tests

```sh
suraes test
```
