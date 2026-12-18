// Usage: node node_tool.js sign|verify KEYS OUT_OR_DIR   (jose and jsonwebtoken)
const fs = require("fs"), path = require("path"), crypto = require("crypto");
const jose = require("jose"), jsonwebtoken = require("jsonwebtoken");
const [, , mode, KEYS, target] = process.argv;
const ALGS = ["HS256", "HS384", "HS512", "RS256", "RS384", "RS512", "PS256", "PS384", "PS512", "ES256", "ES384"];
const CLAIMS = { sub: "xcheck", iss: "x", aud: "api", exp: 4102444800, n: 1 };
const pem = (n) => fs.readFileSync(path.join(KEYS, n + ".pem"), "utf8");
const pemName = (a) => (a[0] === "R" || a[0] === "P" ? "rsa" : a === "ES256" ? "ec256" : "ec384");
const secret = fs.readFileSync(path.join(KEYS, "hs.key"));
(async () => {
  if (mode === "sign") {
    const j = {}, w = {};
    for (const a of ALGS) {
      const k = a.startsWith("HS") ? secret : crypto.createPrivateKey(pem(pemName(a)));
      j[a] = await new jose.SignJWT(CLAIMS).setProtectedHeader({ alg: a }).sign(k);
      w[a] = jsonwebtoken.sign(CLAIMS, a.startsWith("HS") ? secret : pem(pemName(a)), { algorithm: a });
    }
    fs.writeFileSync(target.replace(/\.json$/, "") + "-jose.json", JSON.stringify(j, null, 1));
    fs.writeFileSync(target.replace(/\.json$/, "") + "-jsonwebtoken.json", JSON.stringify(w, null, 1));
  } else {
    for (const f of fs.readdirSync(target).filter((x) => x.endsWith(".json")).sort()) {
      const who = f.slice(0, -5), toks = JSON.parse(fs.readFileSync(path.join(target, f), "utf8"));
      for (const a of ALGS) {
        const priv = a.startsWith("HS") ? secret : crypto.createPrivateKey(pem(pemName(a)));
        const pub = a.startsWith("HS") ? secret : crypto.createPublicKey(priv);
        let r = "ok";
        try { await jose.jwtVerify(toks[a], pub, { algorithms: [a], audience: "api" }); } catch (e) { r = "FAIL " + e.code; }
        console.log(`node-jose\t${who}\t${a}\t${r}`);
        r = "ok";
        try { jsonwebtoken.verify(toks[a], a.startsWith("HS") ? secret : pub.export({ type: "spki", format: "pem" }), { algorithms: [a], audience: "api" }); } catch (e) { r = "FAIL " + e.message; }
        console.log(`node-jsonwebtoken\t${who}\t${a}\t${r}`);
      }
    }
  }
})();
