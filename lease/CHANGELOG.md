# Changelog

## 0.1.0

The first version.

- `leases(store, ttl=)` with `tryHold`, `hold` (in turn, over all servers), `run`, `lead` and
  `count`; `seats` for more than one holder.
- `Held`: a token that rises with every holder, `isHeld`, `check`, `waitLost`, `release`; it is
  renewed in the background and given back when it is dropped or its task is cancelled.
- Stores: `memory`, `pkg.lease.inredis`, `pkg.lease.inpostgres`, or your own `Store`.
