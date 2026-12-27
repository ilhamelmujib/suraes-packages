# Changelog

## 0.1.0

The first version.

- `standard`, `github`, `stripe`, `slack` and `shopify` make a `Receiver`, whose `check` says whether
  a webhook is from them.
- `Sender.send` sends a signed webhook once, to addresses on the open internet only; `waitAfter`
  says when to try again.
- `sign`, `newSecret`, `newId`.
