# Results

Best of the runs; the libraries and the key files are on one machine (Apple M5, macOS). One process per run.

## Operations per second (higher is better)

| Workload | suraes | jsonwebtoken (Rust) | golang-jwt v5 (Go) | jose (Node) | jsonwebtoken (Node) | PyJWT (Python) |
|---|---:|---:|---:|---:|---:|---:|
| HS256 sign | 706,759 | **1,821,394** | 913,017 | 56,405 | 104,181 | 129,629 |
| HS256 verify | 280,074 | **915,592** | 604,580 | 63,890 | 79,700 | 62,983 |
| decode + validate typed claims (HS256; exp, iss, aud, sub) | 270,138 | **901,575** | 603,704 | 62,972 | 80,614 | 61,953 |
| RS256 sign (2048-bit) | 1,423 | 2,185 | 1,577 | 2,943 | 3,076 | **3,162** |
| RS256 verify | 33,144 | **97,707** | 47,093 | 40,248 | 75,073 | 34,944 |
| PS256 sign | 1,407 | 2,181 | 1,564 | 2,932 | 3,058 | **3,133** |
| PS256 verify | 31,233 | **94,838** | 46,620 | 37,997 | 69,627 | 33,202 |
| ES256 sign | 10,874 | **63,118** | 62,396 | 31,008 | 49,180 | 59,785 |
| ES256 verify | 4,042 | **38,119** | 28,001 | 18,659 | 25,147 | 21,779 |
| JWKS parse (3 RSA + 3 EC keys, ready to verify with) | 7,392 | **312,175** | 199,601 | 20,458 | 21,189 | 26,107 |

Start: process start to the first token signed and checked (ms, lower is better): jose (Node) 30.0, jsonwebtoken (Node) 20.0, PyJWT (Python) 50.0

## CPU time per operation (µs, user + sys of the process minus its own start-up run; lower is better)

| Workload | suraes | jsonwebtoken (Rust) | golang-jwt v5 (Go) | jose (Node) | jsonwebtoken (Node) | PyJWT (Python) |
|---|---:|---:|---:|---:|---:|---:|
| HS256 sign | 1.40 | **0.50** | 1.10 | 18.9 | 10.0 | 7.70 |
| HS256 verify | 3.50 | **1.00** | 1.70 | 16.9 | 12.9 | 15.8 |
| decode + validate typed claims (HS256; exp, iss, aud, sub) | 3.60 | **1.10** | 1.70 | 17.1 | 12.8 | 16.1 |
| RS256 sign (2048-bit) | 700 | 533 | 700 | 367 | **367** | **367** |
| RS256 verify | 30.0 | **16.7** | 20.0 | 30.0 | **16.7** | 33.3 |
| PS256 sign | 700 | 533 | 700 | 367 | **367** | 400 |
| PS256 verify | 30.0 | **16.7** | 20.0 | 33.3 | **16.7** | 36.7 |
| ES256 sign | 66.7 | 66.7 | **0.00** | 33.3 | 33.3 | **0.00** |
| ES256 verify | 233 | 66.7 | 33.3 | 66.7 | 66.7 | **0.00** |
| JWKS parse (3 RSA + 3 EC keys, ready to verify with) | 133 | **0.00** | **0.00** | 33.3 | 66.7 | **0.00** |

## Peak memory (MB, lower is better)

| | suraes | jsonwebtoken (Rust) | golang-jwt v5 (Go) | jose (Node) | jsonwebtoken (Node) | PyJWT (Python) |
|---|---:|---:|---:|---:|---:|---:|
| smallest workload | 1.67 | 1.95 | 9.73 | 59.6 | 57.1 | 32.8 |
| largest workload | 2.17 | 2.83 | 17.5 | 91.0 | 65.5 | 35.2 |
