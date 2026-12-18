// The benchmark program of the hf-hub crate (same modes as the suraes one).
//
//   hfbench [sync|tokio] noop
//   hfbench sync file REPO FILE
//   hfbench sync snapshot REPO [PATTERN…]   (the crate has no snapshot: info + a get per file)
//   hfbench sync warm REPO FILE N
//   hfbench sync offline REPO FILE N        (the cache lookup only)
//
// HF_HOME and HF_ENDPOINT are read, as by the other clients.
use hf_hub::api::sync::ApiBuilder as Sync;
use hf_hub::api::tokio::ApiBuilder as Tok;
use hf_hub::Cache;
use std::time::Instant;

fn matches(name: &str, patterns: &[String]) -> bool {
    if patterns.is_empty() {
        return true;
    }
    patterns.iter().any(|p| glob(name, p))
}

fn glob(name: &str, p: &str) -> bool {
    // only the shapes the benchmark uses: `*.ext`, `*` and exact names
    if p == "*" {
        return true;
    }
    if let Some(ext) = p.strip_prefix('*') {
        return name.ends_with(ext);
    }
    name == p
}

#[tokio::main]
async fn main() {
    let a: Vec<String> = std::env::args().collect();
    let flavor = a.get(1).map(String::as_str).unwrap_or("sync");
    let mode = a.get(2).map(String::as_str).unwrap_or("noop");
    if mode == "noop" {
        return;
    }
    let repo = a[3].clone();
    match (flavor, mode) {
        ("sync", "file") => {
            let api = Sync::from_env().build().unwrap();
            println!("{}", api.model(repo).get(&a[4]).unwrap().display());
        }
        ("tokio", "file") => {
            let api = Tok::from_env().build().unwrap();
            println!("{}", api.model(repo).get(&a[4]).await.unwrap().display());
        }
        ("sync", "snapshot") => {
            let api = Sync::from_env().build().unwrap();
            let r = api.model(repo);
            let info = r.info().unwrap();
            let pats: Vec<String> = a[4..].to_vec();
            let mut last = String::new();
            for s in info.siblings {
                if matches(&s.rfilename, &pats) {
                    last = r.get(&s.rfilename).unwrap().display().to_string();
                }
            }
            println!("{}", last);
        }
        ("tokio", "snapshot") => {
            let api = Tok::from_env().build().unwrap();
            let r = api.model(repo);
            let info = r.info().await.unwrap();
            let pats: Vec<String> = a[4..].to_vec();
            let mut last = String::new();
            let mut tasks = Vec::new();
            for s in info.siblings {
                if matches(&s.rfilename, &pats) {
                    let r = api.model(a[3].clone());
                    tasks.push(tokio::spawn(async move { r.get(&s.rfilename).await.unwrap().display().to_string() }));
                }
            }
            for t in tasks {
                last = t.await.unwrap();
            }
            println!("{}", last);
        }
        (_, "warm") => {
            // the crate answers from the cache when the file is there: no request is made
            let n: usize = a[5].parse().unwrap();
            let api = Sync::from_env().build().unwrap();
            let r = api.model(repo);
            let t = Instant::now();
            let mut last = String::new();
            for _ in 0..n {
                last = r.get(&a[4]).unwrap().display().to_string();
            }
            println!("{}\nlookup_ms {}", last, t.elapsed().as_secs_f64() * 1000.0 / n as f64);
        }
        (_, "offline") => {
            let n: usize = a[5].parse().unwrap();
            let cache = Cache::from_env();
            let r = cache.model(repo);
            let t = Instant::now();
            let mut last = String::new();
            for _ in 0..n {
                last = r.get(&a[4]).unwrap().display().to_string();
            }
            println!("{}\nlookup_ms {}", last, t.elapsed().as_secs_f64() * 1000.0 / n as f64);
        }
        _ => panic!("unknown mode"),
    }
}
