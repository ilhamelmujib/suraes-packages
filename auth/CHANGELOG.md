# Changelog

## 0.1.0

The first version.

- `hash` and `check`: passwords with Argon2id, in the form other libraries use; `renew` tells which hashes are out of date.
- `newSecret`, `setupLink`, `checkCode`, `codeAt`: the six digits of authenticator apps, each good once.
- `recoveryCodes` and `checkRecovery`: codes for when the phone is gone.
