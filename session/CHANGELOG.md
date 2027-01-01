# Changelog

## 0.1.1

- Works with `web` 0.7, so a program can use it together with other packages that need that.

## 0.1.0

The first version.

- `sessions`: starting, finding, renewing and ending sessions; the devices of an account, and signing out of all of them. Only the hash of a token is stored.
- Stores: `session.memory`, `pkg.session.inredis`, `pkg.session.inpostgres`, and your own with the protocol `Store`.
- `pkg.session.http` for the `web` package: the cookie, bearer tokens, and the refusal of requests that another site sends.
