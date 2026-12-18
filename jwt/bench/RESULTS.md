# Results

Best of the runs; the libraries and the key files are on one machine (Apple M5, macOS). One process per run.

## Operations per second (higher is better)

| Workload | suraes | jsonwebtoken (Rust) | golang-jwt v5 (Go) | jose (Node) | jsonwebtoken (Node) | PyJWT (Python) |
|---|---:|---:|---:|---:|---:|---:|
| HS256 sign | 946,755 | **1,813,072** | 921,217 | 56,248 | 103,983 | 128,536 |
| HS256 verify | 311,848 | **914,018** | 609,961 | 64,838 | 80,340 | 62,995 |
| decode + validate typed claims (HS256; exp, iss, aud, sub) | 306,611 | **915,843** | 603,362 | 64,491 | 79,895 | 62,280 |
| RS256 sign (2048-bit) | 1,428 | 2,199 | 1,576 | 2,949 | 3,079 | **3,162** |
| RS256 verify | 33,175 | **97,647** | 47,366 | 42,489 | 74,873 | 35,113 |
| PS256 sign | 1,419 | 2,192 | 1,570 | 2,932 | 3,061 | **3,144** |
| PS256 verify | 31,289 | **95,608** | 46,735 | 41,115 | 69,449 | 33,033 |
| ES256 sign | 10,955 | **63,748** | 63,278 | 31,394 | 48,956 | 59,524 |
| ES256 verify | 4,049 | **38,585** | 28,233 | 19,113 | 25,257 | 21,764 |
| JWKS parse (3 RSA + 3 EC keys, ready to verify with) | 6,497 | **314,136** | 185,414 | 19,861 | 20,386 | 26,096 |

Start: process start to the first token signed and checked (ms, lower is better): jose (Node) 30.0, jsonwebtoken (Node) 30.0, PyJWT (Python) 50.0

## CPU time per operation (µs, user + sys of the process minus its own start-up run; lower is better)

| Workload | suraes | jsonwebtoken (Rust) | golang-jwt v5 (Go) | jose (Node) | jsonwebtoken (Node) | PyJWT (Python) |
|---|---:|---:|---:|---:|---:|---:|
| HS256 sign | 1.00 | **0.50** | 1.10 | 18.9 | 9.90 | 7.70 |
| HS256 verify | 3.10 | **1.00** | 1.60 | 16.6 | 12.7 | 15.8 |
| decode + validate typed claims (HS256; exp, iss, aud, sub) | 3.20 | **1.00** | 1.70 | 16.8 | 12.8 | 16.0 |
| RS256 sign (2048-bit) | 667 | 533 | 700 | 367 | **333** | 367 |
| RS256 verify | 30.0 | 16.7 | 20.0 | 26.7 | **13.3** | 33.3 |
| PS256 sign | 700 | 533 | 700 | 367 | **333** | 367 |
| PS256 verify | 30.0 | **16.7** | 20.0 | 30.0 | **16.7** | 33.3 |
| ES256 sign | 66.7 | 66.7 | **0.00** | 33.3 | **0.00** | **0.00** |
| ES256 verify | 233 | 66.7 | 33.3 | 66.7 | 33.3 | **0.00** |
| JWKS parse (3 RSA + 3 EC keys, ready to verify with) | 133 | **0.00** | **0.00** | 33.3 | 33.3 | **0.00** |

## Peak memory (MB, lower is better)

| | suraes | jsonwebtoken (Rust) | golang-jwt v5 (Go) | jose (Node) | jsonwebtoken (Node) | PyJWT (Python) |
|---|---:|---:|---:|---:|---:|---:|
| smallest workload | 1.73 | 1.95 | 10.0 | 59.6 | 57.3 | 32.8 |
| largest workload | 2.20 | 2.84 | 17.3 | 91.4 | 66.0 | 35.1 |
