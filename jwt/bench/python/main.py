#!/usr/bin/env python3
"""PyJWT on the workloads of bench/README.md: `main.py <workload>`."""
import json, os, sys, time
import jwt
from jwt import PyJWKSet
from cryptography.hazmat.primitives import serialization

KEYS = os.environ.get("BENCH_KEYS", "../keys")
N = int(os.environ.get("BENCH_N", "1000"))
HS = b"0123456789abcdef0123456789abcdef"


def claims():
    now = int(time.time())
    return {"sub": "user-1234", "iss": "https://auth.example.com", "aud": "api", "exp": now + 3600, "iat": now, "role": "editor", "admin": False}


def load(name):
    return serialization.load_pem_private_key(open(f"{KEYS}/{name}.pem", "rb").read(), None)


def setup(prefix):
    if prefix == "hs256":
        return HS, HS, "HS256"
    if prefix in ("rs256", "ps256"):
        k = load("rsa")
        return k, k.public_key(), prefix.upper()
    if prefix == "es256":
        k = load("ec256")
        return k, k.public_key(), "ES256"
    raise SystemExit("unknown algorithm " + prefix)


def emit(name, ops, secs):
    print(f"{name}\t{ops}\t{secs:.6f}")


def main():
    w = sys.argv[1] if len(sys.argv) > 1 else "hs256_sign"
    if w == "startup":
        tok = jwt.encode(claims(), HS, algorithm="HS256")
        c = jwt.decode(tok, HS, algorithms=["HS256"], audience="api")
        print(f"startup\t1\t{len(c['sub'])}")
        return
    if w == "jwks":
        text = open(f"{KEYS}/jwks.json").read()
        total = 0
        t0 = time.perf_counter()
        for _ in range(N):
            s = PyJWKSet.from_dict(json.loads(text))
            total += len(s.keys)
        dt = time.perf_counter() - t0
        assert total == N * 6
        emit("jwks", N, dt)
        return
    prefix, op = w.split("_")
    sk, vk, alg = setup(prefix)
    c = claims()
    warm = min(N // 10, 100)
    if op == "sign":
        for _ in range(warm):
            jwt.encode(c, sk, algorithm=alg)
        t0 = time.perf_counter()
        n = 0
        for _ in range(N):
            n += len(jwt.encode(c, sk, algorithm=alg))
        emit(w, N, time.perf_counter() - t0)
        assert n
        return
    token = jwt.encode(c, sk, algorithm=alg)
    kw = dict(algorithms=[alg], audience="api")
    if op == "decode":
        kw.update(issuer="https://auth.example.com", leeway=5, options={"require": ["exp"]})

    def one():
        out = jwt.decode(token, vk, **kw)
        if op == "decode" and out["sub"] != "user-1234":
            raise SystemExit("bad subject")
        return out["exp"]

    for _ in range(warm):
        one()
    t0 = time.perf_counter()
    s = 0
    for _ in range(N):
        s += one()
    emit(w, N, time.perf_counter() - t0)
    assert s


main()
