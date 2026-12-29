# Changelog

## Unreleased

- The fields that hold locks and atomics are `let`, so reading them takes no bookkeeping.

## 0.1.0

The first version.

- `push.apns`: Apple's service directly, over HTTP/2, with a token signed by the `.p8` key
  (made again after 50 minutes, as Apple asks for one between 20 and 60 minutes old).
- `push.fcm`: Firebase's HTTP v1 API, with a service account's key file; topics and
  conditions, and following a topic through the v1 addresses.
- One `Message` for both, silent ones included, with room for members the package does not
  know (`aps`, `android`).
- `sendAll`: many devices at once, with a result for each.
- `PushError` with `isDead()` and `retryAfter()`.

Not done: Web Push, certificates, other push types than alert and background. Not yet tried
with an account of Apple or Google.
