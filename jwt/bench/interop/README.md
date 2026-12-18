# Interoperability checks

`run.sh` makes every tool sign one token per algorithm with the same test keys
(`../keys/`, test keys only) and then every tool verify every other tool's tokens:
suraes (this package), Python PyJWT 2 with `cryptography`, Go golang-jwt v5, and Node
`jose` and `jsonwebtoken`. A cell is `ok` or the error. Every cell must be `ok`.

```sh
sh run.sh        # needs python3, go, node/npm; installs the libraries in ./work
```
