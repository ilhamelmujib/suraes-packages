# Changelog

## 0.1.0

The first version, not released yet.

- `connect` makes an `Api`: `get`, `post`, `put`, `patch`, `delete`, `act`, `ask`, `upload`, `download`.
- A token renewed once for all requests that wait (`renew:`), and `onSignedOut:` when a session is over.
- A `GET` asked again when the server was not reached or is busy.
- `pretend:`, a server for tests.
