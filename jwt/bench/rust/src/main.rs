// The jsonwebtoken crate (aws-lc-rs backend) on the workloads of bench/README.md: `jwtbench <workload>`.
use jsonwebtoken::jwk::JwkSet;
use jsonwebtoken::{decode, encode, Algorithm, DecodingKey, EncodingKey, Header, Validation};
use serde::{Deserialize, Serialize};
use std::time::{Instant, SystemTime, UNIX_EPOCH};

#[derive(Serialize, Deserialize)]
struct Claims {
    sub: String,
    iss: String,
    aud: String,
    exp: u64,
    iat: u64,
    role: String,
    admin: bool,
}

fn claims() -> Claims {
    let now = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_secs();
    Claims { sub: "user-1234".into(), iss: "https://auth.example.com".into(), aud: "api".into(), exp: now + 3600, iat: now, role: "editor".into(), admin: false }
}

fn keys_dir() -> String {
    std::env::var("BENCH_KEYS").unwrap_or_else(|_| "../keys".into())
}

fn read(name: &str) -> Vec<u8> {
    std::fs::read(format!("{}/{}", keys_dir(), name)).unwrap()
}

fn setup(prefix: &str) -> (EncodingKey, DecodingKey, Algorithm) {
    match prefix {
        "hs256" => (EncodingKey::from_secret(b"0123456789abcdef0123456789abcdef"), DecodingKey::from_secret(b"0123456789abcdef0123456789abcdef"), Algorithm::HS256),
        "rs256" => (EncodingKey::from_rsa_pem(&read("rsa.pem")).unwrap(), DecodingKey::from_rsa_pem(&read("rsa_pub.pem")).unwrap(), Algorithm::RS256),
        "ps256" => (EncodingKey::from_rsa_pem(&read("rsa.pem")).unwrap(), DecodingKey::from_rsa_pem(&read("rsa_pub.pem")).unwrap(), Algorithm::PS256),
        "es256" => (EncodingKey::from_ec_pem(&read("ec256.pem")).unwrap(), DecodingKey::from_ec_pem(&read("ec256_pub.pem")).unwrap(), Algorithm::ES256),
        _ => panic!("unknown algorithm {prefix}"),
    }
}

fn emit(name: &str, ops: u64, secs: f64) {
    println!("{name}\t{ops}\t{secs:.6}");
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let w = args.get(1).map(String::as_str).unwrap_or("hs256_sign");
    let n: u64 = std::env::var("BENCH_N").ok().and_then(|s| s.parse().ok()).unwrap_or(1000);
    if w == "startup" {
        let (ek, dk, a) = setup("hs256");
        let t = encode(&Header::new(a), &claims(), &ek).unwrap();
        let mut v = Validation::new(a);
        v.set_audience(&["api"]);
        let d = decode::<Claims>(&t, &dk, &v).unwrap();
        println!("startup\t1\t{}", d.claims.sub.len());
        return;
    }
    if w == "jwks" {
        let text = String::from_utf8(read("jwks.json")).unwrap();
        let mut total = 0u64;
        let t0 = Instant::now();
        for _ in 0..n {
            let set: JwkSet = serde_json::from_str(&text).unwrap();
            for k in &set.keys {
                let _ = DecodingKey::from_jwk(k).unwrap();
                total += 1;
            }
        }
        let d = t0.elapsed().as_secs_f64();
        assert_eq!(total, n * 6);
        emit("jwks", n, d);
        return;
    }
    let (prefix, op) = w.split_once('_').unwrap();
    let (ek, dk, a) = setup(prefix);
    let c = claims();
    let warm = (n / 10).min(100);
    if op == "sign" {
        for _ in 0..warm {
            encode(&Header::new(a), &c, &ek).unwrap();
        }
        let t0 = Instant::now();
        let mut l = 0usize;
        for _ in 0..n {
            l += encode(&Header::new(a), &c, &ek).unwrap().len();
        }
        emit(w, n, t0.elapsed().as_secs_f64());
        assert!(l > 0);
        return;
    }
    let token = encode(&Header::new(a), &c, &ek).unwrap();
    let mut v = Validation::new(a);
    v.set_audience(&["api"]);
    if op == "decode" {
        v.set_issuer(&["https://auth.example.com"]);
        v.sub = Some("user-1234".into());
        v.leeway = 5;
        v.set_required_spec_claims(&["exp", "iss", "aud", "sub"]);
    }
    for _ in 0..warm {
        decode::<Claims>(&token, &dk, &v).unwrap();
    }
    let t0 = Instant::now();
    let mut s = 0u64;
    for _ in 0..n {
        s += decode::<Claims>(&token, &dk, &v).unwrap().claims.exp;
    }
    emit(w, n, t0.elapsed().as_secs_f64());
    assert!(s > 0);
}
