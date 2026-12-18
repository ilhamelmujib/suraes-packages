// Node jose and jsonwebtoken on the workloads of bench/README.md: `node main.js <lib> <workload>`.
const fs = require("fs"), crypto = require("crypto");
const KEYS = process.env.BENCH_KEYS || "../keys";
const N = parseInt(process.env.BENCH_N || "1000", 10);
const [, , lib, w] = process.argv;
const HS = Buffer.from("0123456789abcdef0123456789abcdef");
const now = Math.floor(Date.now() / 1000);
const claims = () => ({ sub: "user-1234", iss: "https://auth.example.com", aud: "api", exp: now + 3600, iat: now, role: "editor", admin: false });
const load = (n) => crypto.createPrivateKey(fs.readFileSync(`${KEYS}/${n}.pem`));
function setup(prefix) {
  if (prefix === "hs256") return [HS, HS, "HS256"];
  if (prefix === "rs256" || prefix === "ps256") { const k = load("rsa"); return [k, crypto.createPublicKey(k), prefix.toUpperCase()]; }
  if (prefix === "es256") { const k = load("ec256"); return [k, crypto.createPublicKey(k), "ES256"]; }
  throw new Error("unknown algorithm " + prefix);
}
const emit = (name, ops, secs) => console.log(`${name}\t${ops}\t${secs.toFixed(6)}`);
const secs = (t0) => Number(process.hrtime.bigint() - t0) / 1e9;
(async () => {
  const jose = lib === "jose" ? require("jose") : null;
  const jsonwebtoken = lib === "jsonwebtoken" ? require("jsonwebtoken") : null;
  if (w === "startup") {
    if (jose) {
      const t = await new jose.SignJWT(claims()).setProtectedHeader({ alg: "HS256" }).sign(HS);
      const r = await jose.jwtVerify(t, HS, { algorithms: ["HS256"], audience: "api" });
      console.log(`startup\t1\t${r.payload.sub.length}`);
    } else {
      const t = jsonwebtoken.sign(claims(), HS, { algorithm: "HS256" });
      const r = jsonwebtoken.verify(t, HS, { algorithms: ["HS256"], audience: "api" });
      console.log(`startup\t1\t${r.sub.length}`);
    }
    return;
  }
  if (w === "jwks") {
    const text = fs.readFileSync(`${KEYS}/jwks.json`, "utf8");
    let total = 0;
    const t0 = process.hrtime.bigint();
    for (let i = 0; i < N; i++) {
      const set = JSON.parse(text);
      for (const k of set.keys) {
        // a key object ready to verify with (what both libraries build before use)
        crypto.createPublicKey({ key: k, format: "jwk" });
        total++;
      }
    }
    const d = secs(t0);
    if (total !== N * 6) throw new Error("expected 6 keys per set");
    emit("jwks", N, d);
    return;
  }
  const [prefix, op] = w.split("_");
  const [sk, vk, alg] = setup(prefix);
  const c = claims();
  const warm = Math.min(Math.floor(N / 10), 100);
  if (op === "sign") {
    const one = jose ? () => new jose.SignJWT(c).setProtectedHeader({ alg }).sign(sk) : () => jsonwebtoken.sign(c, sk, { algorithm: alg });
    for (let i = 0; i < warm; i++) await one();
    const t0 = process.hrtime.bigint();
    let l = 0;
    for (let i = 0; i < N; i++) l += (await one()).length;
    emit(w, N, secs(t0));
    if (!l) throw new Error("no output");
    return;
  }
  const token = jose ? await new jose.SignJWT(c).setProtectedHeader({ alg }).sign(sk) : jsonwebtoken.sign(c, sk, { algorithm: alg });
  const jopts = { algorithms: [alg], audience: "api" };
  const wopts = { algorithms: [alg], audience: "api" };
  if (op === "decode") {
    Object.assign(jopts, { issuer: "https://auth.example.com", subject: "user-1234", clockTolerance: 5, requiredClaims: ["exp"] });
    Object.assign(wopts, { issuer: "https://auth.example.com", subject: "user-1234", clockTolerance: 5 });
  }
  const one = jose ? async () => (await jose.jwtVerify(token, vk, jopts)).payload.exp : async () => jsonwebtoken.verify(token, vk, wopts).exp;
  for (let i = 0; i < warm; i++) await one();
  const t0 = process.hrtime.bigint();
  let s = 0;
  for (let i = 0; i < N; i++) s += await one();
  emit(w, N, secs(t0));
  if (!s) throw new Error("no claims");
})().catch((e) => { console.error(e); process.exit(1); });
