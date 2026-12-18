import json, os, sys, glob
import jwt  # PyJWT

KEYS = sys.argv[2]
ALGS = ["HS256", "HS384", "HS512", "RS256", "RS384", "RS512", "PS256", "PS384", "PS512", "ES256", "ES384"]
CLAIMS = {"sub": "xcheck", "iss": "x", "aud": "api", "exp": 4102444800, "n": 1}


def key(alg, private):
    if alg.startswith("HS"):
        return open(os.path.join(KEYS, "hs.key"), "rb").read()
    name = {"R": "rsa", "P": "rsa"}.get(alg[0]) or ("ec256" if alg == "ES256" else "ec384")
    pem = open(os.path.join(KEYS, name + ".pem"), "rb").read()
    if private:
        return pem
    from cryptography.hazmat.primitives import serialization
    k = serialization.load_pem_private_key(pem, None)
    return k.public_key()


if sys.argv[1] == "sign":
    out = {a: jwt.encode(CLAIMS, key(a, True), algorithm=a) for a in ALGS}
    json.dump(out, open(sys.argv[3], "w"), indent=1)
else:
    for f in sorted(glob.glob(os.path.join(sys.argv[3], "*.json"))):
        who = os.path.basename(f)[:-5]
        toks = json.load(open(f))
        for a in ALGS:
            try:
                c = jwt.decode(toks[a], key(a, False), algorithms=[a], audience="api")
                assert c["sub"] == "xcheck"
                r = "ok"
            except Exception as e:
                r = "FAIL " + type(e).__name__ + " " + str(e)[:60]
            print(f"py-pyjwt\t{who}\t{a}\t{r}")
