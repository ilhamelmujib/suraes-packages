# Results

Best of the runs; the libraries and the key files are on one machine (Apple M5, macOS). One process per run.

## Operations per second (higher is better)

| Workload | suraes | jsonwebtoken (Rust) | golang-jwt v5 (Go) | jose (Node) | jsonwebtoken (Node) | PyJWT (Python) |
|---|---:|---:|---:|---:|---:|---:|
| HS256 sign | 930,371 | **1,804,403** | 912,850 | 56,349 | 103,472 | 129,637 |
| HS256 verify | 309,434 | **916,649** | 605,903 | 64,776 | 80,052 | 62,649 |
| decode + validate typed claims (HS256; exp, iss, aud, sub) | 303,761 | **912,184** | 603,253 | 63,469 | 79,670 | 62,292 |
| RS256 sign (2048-bit) | 1,423 | 2,192 | 1,575 | 2,947 | 3,082 | **3,172** |
| RS256 verify | 50,659 | **97,790** | 47,293 | 40,536 | 74,722 | 35,119 |
| PS256 sign | 1,414 | 2,182 | 1,569 | 2,935 | 3,061 | **3,153** |
| PS256 verify | 46,366 | **95,211** | 46,671 | 39,740 | 69,644 | 33,174 |
| ES256 sign | 10,846 | 63,025 | **63,065** | 30,807 | 49,562 | 60,253 |
| ES256 verify | 3,988 | **38,144** | 28,278 | 18,630 | 25,291 | 21,687 |
| JWKS parse (3 RSA + 3 EC keys, ready to verify with) | 12,970 | **302,115** | 198,675 | 19,967 | 20,783 | 26,135 |

Start: process start to the first token signed and checked (ms, lower is better): jose (Node) 30.0, jsonwebtoken (Node) 30.0, PyJWT (Python) 50.0

## CPU time per operation (µs, user + sys of the process minus its own start-up run; lower is better)

| Workload | suraes | jsonwebtoken (Rust) | golang-jwt v5 (Go) | jose (Node) | jsonwebtoken (Node) | PyJWT (Python) |
|---|---:|---:|---:|---:|---:|---:|
| HS256 sign | 1.00 | **0.50** | 1.10 | 18.8 | 10.1 | 7.80 |
| HS256 verify | 3.20 | **1.00** | 1.70 | 16.7 | 12.8 | 15.9 |
| decode + validate typed claims (HS256; exp, iss, aud, sub) | 3.20 | **1.00** | 1.70 | 17.0 | 12.9 | 16.1 |
| RS256 sign (2048-bit) | 700 | 533 | 700 | 367 | **367** | 400 |
| RS256 verify | 20.0 | **16.7** | 20.0 | 30.0 | **16.7** | 36.7 |
| PS256 sign | 700 | 533 | 700 | 367 | **367** | 400 |
| PS256 verify | 20.0 | **16.7** | 20.0 | 30.0 | **16.7** | 36.7 |
| ES256 sign | 66.7 | 66.7 | **0.00** | 33.3 | 33.3 | **0.00** |
| ES256 verify | 233 | 66.7 | **33.3** | 66.7 | 66.7 | 33.3 |
| JWKS parse (3 RSA + 3 EC keys, ready to verify with) | 66.7 | **0.00** | **0.00** | 33.3 | 66.7 | 33.3 |

## Peak memory (MB, lower is better)

| | suraes | jsonwebtoken (Rust) | golang-jwt v5 (Go) | jose (Node) | jsonwebtoken (Node) | PyJWT (Python) |
|---|---:|---:|---:|---:|---:|---:|
| smallest workload | 1.70 | 1.95 | 9.83 | 59.5 | 57.2 | 32.8 |
| largest workload | 2.20 | 2.86 | 17.0 | 91.0 | 65.8 | 35.1 |
