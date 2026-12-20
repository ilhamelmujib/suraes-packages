// ID token validation with a key set already in memory: the `openidconnect` crate.
// (The crate does not fetch or cache keys: fetching the key set is the caller's job, so the
// loop below is exactly the validation.) Prints "alg threads ops_per_second" lines.
use base64::Engine;
use jsonwebtoken::{encode, Algorithm, EncodingKey, Header};
use openidconnect::core::{CoreIdToken, CoreIdTokenVerifier, CoreJsonWebKeySet, CoreJwsSigningAlgorithm};
use openidconnect::{ClientId, IssuerUrl, Nonce};
use p256::pkcs8::EncodePrivateKey;
use rsa::pkcs1::EncodeRsaPrivateKey;
use rsa::traits::PublicKeyParts;
use serde_json::json;
use std::str::FromStr;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

fn b64(b: &[u8]) -> String {
    base64::engine::general_purpose::URL_SAFE_NO_PAD.encode(b)
}

fn run(name: &str, alg: Algorithm, key: EncodingKey, jwk: serde_json::Value) {
    let issuer = "https://idp.example";
    let now = SystemTime::now().duration_since(UNIX_EPOCH).unwrap().as_secs();
    let claims = json!({"iss": issuer, "sub": "user-42", "aud": "app", "exp": now + 3600, "iat": now, "nonce": "n-0S6_WzA2Mj", "email": "ani@example.com"});
    let mut header = Header::new(alg);
    header.kid = Some("k1".to_string());
    let raw = encode(&header, &claims, &key).unwrap();
    let set: CoreJsonWebKeySet = serde_json::from_value(json!({"keys": [jwk]})).unwrap();
    let allowed = if matches!(alg, Algorithm::ES256) { CoreJwsSigningAlgorithm::EcdsaP256Sha256 } else { CoreJwsSigningAlgorithm::RsaSsaPkcs1V15Sha256 };
    let verifier = Arc::new(
        CoreIdTokenVerifier::new_public_client(
            ClientId::new("app".to_string()),
            IssuerUrl::new(issuer.to_string()).unwrap(),
            set,
        )
        .set_allowed_algs(vec![allowed]),
    );
    let check = {
        let verifier = verifier.clone();
        let raw = raw.clone();
        move || {
            let t = CoreIdToken::from_str(&raw).unwrap();
            let c = t
                .claims(&verifier, |n: Option<&Nonce>| match n {
                    Some(n) if n.secret() == "n-0S6_WzA2Mj" => Ok(()),
                    _ => Err("nonce".to_string()),
                })
                .unwrap();
            assert_eq!(c.subject().as_str(), "user-42");
        }
    };
    check();
    for threads in [1usize, 4] {
        let mut best = 0.0f64;
        for _ in 0..3 {
            let n = Arc::new(AtomicU64::new(0));
            let start = Instant::now();
            let stop = start + Duration::from_secs(2);
            let mut hs = vec![];
            for _ in 0..threads {
                let n = n.clone();
                let check = check.clone();
                hs.push(std::thread::spawn(move || {
                    let mut local = 0u64;
                    while Instant::now() < stop {
                        for _ in 0..50 {
                            check();
                        }
                        local += 50;
                    }
                    n.fetch_add(local, Ordering::Relaxed);
                }));
            }
            for h in hs {
                h.join().unwrap();
            }
            let ops = n.load(Ordering::Relaxed) as f64 / start.elapsed().as_secs_f64();
            if ops > best {
                best = ops;
            }
        }
        println!("{} {} {:.0}", name, threads, best);
    }
}

fn main() {
    // ES256
    let sk = p256::SecretKey::random(&mut rand::thread_rng());
    let pk = sk.public_key();
    let pt = p256::EncodedPoint::from(&pk);
    let jwk = json!({"kty":"EC","crv":"P-256","use":"sig","alg":"ES256","kid":"k1","x":b64(pt.x().unwrap()),"y":b64(pt.y().unwrap())});
    let der = sk.to_pkcs8_der().unwrap();
    run("ES256", Algorithm::ES256, EncodingKey::from_ec_der(der.as_bytes()), jwk);
    // RS256
    let rk = rsa::RsaPrivateKey::new(&mut rand::thread_rng(), 2048).unwrap();
    let rp = rk.to_public_key();
    let jwk = json!({"kty":"RSA","use":"sig","alg":"RS256","kid":"k1","n":b64(&rp.n().to_bytes_be()),"e":b64(&rp.e().to_bytes_be())});
    let der = rk.to_pkcs1_der().unwrap();
    run("RS256", Algorithm::RS256, EncodingKey::from_rsa_der(der.as_bytes()), jwk);
}
