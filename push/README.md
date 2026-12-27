# push

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/push-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-an%20Apple%20or%20Firebase%20key-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Push notifications to phones, from a server.** Apple's service (APNs) directly, and
Firebase Cloud Messaging (FCM, the HTTP v1 API) for Android and, if you like, for iPhones
too. One `Message` for both, many at once over one HTTP/2 connection, and errors that say
what to do: delete the token, wait so many seconds, or look at the settings.

```sh
suraes add push                 # or push@0.1.0
```

Needs suraes 0.7.

## Quick start

```suraes
import std.fs
import pkg.push
import pkg.push.{Message}

let iphones = push.apns(key: fs.readText("AuthKey.p8")?, keyId: "ABC1234567", team: "DEF7654321", topic: "com.example.app")?
let androids = push.fcm(fs.readText("service-account.json")?)?

let hello = Message(title: "Budi", body: "See you at nine?", data: ["chat": "42"], group: "chat-42", sound: "default")
when iphones.send(token, hello) {
    .ok(id) -> print("sent {id}")
    .err(e) -> if e.isDead() {
        forget(token)
    }
}
let results = androids.sendAll(tokens, hello)      // in the order of the tokens
```

A client is made once and used by every task of the server. It connects with the first
message, signs its own tokens, and connects again when the service ends the connection.

## What it does

| | |
|---|---|
| `push.apns(key: , keyId: , team: , topic: , address: )` | a client for one iPhone app: the text of its `.p8` key, the key's id, the team's id and the bundle id. `address=push.SANDBOX` for an app that Xcode put on the phone |
| `push.fcm(account)` | a client for one Firebase project: the text of a service account's key file |
| `send(token, message)` | to one device: the id the service gave the message, or a `PushError` |
| `sendAll(tokens, message, parallel: 200)` | to many, `parallel` at once: a result for each, in order |
| `sendToTopic`, `sendToCondition`, `follow`, `unfollow` | Firebase's topics |
| `close()` | ends the connections |

Both take `connections=` (1; the requests share them), `timeout=` (30 seconds for a
message, the connecting included) and `roots=`.

### The message

| Field | iPhone | Android |
|---|---|---|
| `title`, `body`, `subtitle` | the texts | the texts (no subtitle) |
| `data` | beside `aps`, for the app | `data` |
| `group` | a new message takes the place of the one before it (hashed when longer than Apple's 64 bytes) | the same (`collapse_key` and `tag`) |
| `thread` | shown together | |
| `badge`, `sound`, `image` | the number on the icon, a sound; the app needs an extension for the image | the same, the image by itself |
| `action`, `channel` | the category | the intent's action, the channel |
| `ttl` | how long the service keeps it for a phone that is off | the same |
| `urgent=false` | may wait, saves the battery | the same |
| `aps`, `android` | any other member, as Apple writes it | as Firebase writes it |

**A message without texts is silent**: it wakes the app with `data` and shows nothing. It
is sent as Apple asks (in the background, never urgent).

### The errors

| `PushError` | Meaning | `isDead()` | `retryAfter()` |
|---|---|---|---|
| `.unregistered(since)` | the app is gone from the device, or has a new token | **yes: delete the token** | |
| `.badToken(why)` | not known, of another app or project, or of Apple's other environment | no | |
| `.busy(seconds, why)` | too many, or the service is away | | what it said, or what its documentation asks |
| `.network(why)`, `.timeout` | nobody knows whether it was sent | | 10 |
| `.auth(why)` | the key is not accepted | | |
| `.tooLarge(bytes)` | more than 4,096 bytes; not sent | | |
| `.rejected(status, why)` | the service does not take the message | | |

**`.badToken` is not a reason to delete a token**: a server set to the sandbox by mistake
gets it for every phone, and would forget all of them.

The package does not wait and send again by itself, as Apple asks for 15 minutes after a
failure: keep the message, for instance in [jobs](../jobs/), and send it after
`retryAfter()` seconds ([examples/many.sur](examples/many.sur)). Only a message that the
service said it did not look at goes again at once.

## Firebase's topics

`follow` and `unfollow` use the addresses of the v1 API
(`projects/…/registrations/…/topicSubscriptions`). The older ones
(`iid.googleapis.com/iid/v1:batchAdd`) belong to a service that Google calls deprecated and
removes on 29 September 2027. The new ones take one device at a time.

## Checked against

- **Servers of our own** that speak HTTP/2 as the services do (`tests/`, 8 tests): the headers
  and bodies of each kind of message, each answer's meaning, a limit of one request until
  the first was good and twenty after it, connections that end, requests refused or
  never answered.
- **The real services, with a key they do not know** (26 December 2026): Apple's production
  and sandbox servers answered `InvalidProviderToken`, and Google's `invalid_grant` and
  `UNAUTHENTICATED`, also for a topic. So the connection, HTTP/2, and the way in are right.
- **Not yet: a message that arrived on a phone.** That needs an app, an Apple developer
  account and a Firebase project. Until someone has done it, treat 0.1.0 with that in mind.

**Not done:** Web Push, Huawei's and other makers' services, Apple's certificates instead of
keys, and Live Activities, VoIP and other push types than alert and background.

```sh
suraes test        # no key and no other server needed
```
