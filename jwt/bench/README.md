# Benchmarks

The same workloads with each library, in one process per run, on the same machine and the same
test keys ([keys/](keys/), RSA 2048-bit, P-256; test keys only). `run.py` runs every
(library, workload) as a process of its own under `/usr/bin/time -l`, takes the best of
several runs, and writes `results.json` and `RESULTS.md`.

| Workload | What it does |
|---|---|
| start | process start to the first token signed (HS256) and checked |
| `hs256_sign`, `rs256_sign`, `ps256_sign`, `es256_sign` | sign the claims below, one after the other |
| `hs256_verify`, `rs256_verify`, `ps256_verify`, `es256_verify` | verify one token (signature, `exp`, `aud`) and read its claims into the library's typed structure |
| `hs256_decode` | the same with `iss`, `sub`, five seconds of leeway and `exp` required |
| `jwks` | parse a JWKS of 3 RSA and 3 EC keys and build a key ready to verify with, for each |

The claims are `sub`, `iss`, `aud`, `exp`, `iat`, `role`, `admin`; the token is about 250 bytes.
Verification reads them into a struct (suraes `@derive(Json)`, Rust serde, Go struct) or an
object (Node, Python). Every verifier names its algorithm (`algorithms=`, `WithValidMethods`, …)
and the audience. A warm-up of up to 100 operations is not counted.

## Running

```sh
cd suraes && suraes build && cd ..               # this package
(cd go && go build -o gobench .)                  # golang-jwt v5
(cd rust && cargo build --release)                # jsonwebtoken (aws-lc-rs backend)
(cd node && npm install)                          # jose, jsonwebtoken
python3 -m venv venv && venv/bin/pip install pyjwt cryptography
BENCH_PYTHON=venv/bin/python python3 run.py [--runs 5] [--readme] [library] [workload]
```

[interop/](interop/) checks, with the same keys, that the libraries accept each other's tokens.
