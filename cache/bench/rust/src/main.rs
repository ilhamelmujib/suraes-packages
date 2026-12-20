//! The cache workloads of ../README.md for moka (sync) and quick_cache.
//!
//!     cachebench <moka|quick> <workload> <data dir>
//!
//! Prints one line: name, operations, seconds, 0, 0, check (tab-separated).
use std::sync::Arc;
use std::time::Instant;

trait C: Send + Sync {
    fn get(&self, k: i64) -> Option<i64>;
    fn set(&self, k: i64, v: i64);
    fn len(&self) -> i64;
}

struct Moka(moka::sync::Cache<i64, i64>);
impl C for Moka {
    fn get(&self, k: i64) -> Option<i64> {
        self.0.get(&k)
    }
    fn set(&self, k: i64, v: i64) {
        self.0.insert(k, v)
    }
    fn len(&self) -> i64 {
        self.0.run_pending_tasks();
        self.0.entry_count() as i64
    }
}

struct Quick(quick_cache::sync::Cache<i64, i64>);
impl C for Quick {
    fn get(&self, k: i64) -> Option<i64> {
        self.0.get(&k)
    }
    fn set(&self, k: i64, v: i64) {
        self.0.insert(k, v)
    }
    fn len(&self) -> i64 {
        self.0.len() as i64
    }
}

fn new_cache(lib: &str, n: u64) -> Arc<dyn C> {
    match lib {
        "moka" => Arc::new(Moka(moka::sync::Cache::new(n))),
        _ => Arc::new(Quick(quick_cache::sync::Cache::new(n as usize))),
    }
}

fn keys(dir: &str, name: &str) -> Arc<Vec<i64>> {
    let b = std::fs::read(format!("{dir}/{name}")).unwrap();
    Arc::new(b.chunks_exact(8).map(|c| i64::from_le_bytes(c.try_into().unwrap())).collect())
}

fn parallel(threads: usize, f: impl Fn(usize) -> i64 + Send + Sync + 'static) -> (f64, i64) {
    let f = Arc::new(f);
    let t0 = Instant::now();
    let hs: Vec<_> = (0..threads)
        .map(|t| {
            let f = f.clone();
            std::thread::spawn(move || f(t))
        })
        .collect();
    let total = hs.into_iter().map(|h| h.join().unwrap()).sum();
    (t0.elapsed().as_secs_f64(), total)
}

fn read(lib: &str, dir: &str, threads: usize, per: usize, mixed: bool) -> (usize, f64, i64) {
    let ks = keys(dir, "read.bin");
    let c = new_cache(lib, 100_000);
    for i in 0..100_000 {
        c.set(i, i);
    }
    c.len();
    let (secs, total) = parallel(threads, move |t| {
        let mut s = 0;
        let j = t * 7919;
        let m = ks.len() - 1;
        for i in 0..per {
            let k = ks[(j + i) & m];
            if mixed && i & 3 == 3 {
                c.set(k, k);
            } else if let Some(v) = c.get(k) {
                s += v;
            }
        }
        s
    });
    (threads * per, secs, total)
}

fn write(lib: &str, dir: &str) -> (usize, f64, i64) {
    let ks = keys(dir, "trace.bin");
    let c = new_cache(lib, 100_000);
    let t0 = Instant::now();
    for &k in ks.iter() {
        c.set(k, k);
    }
    let secs = t0.elapsed().as_secs_f64();
    (ks.len(), secs, c.len())
}

fn hits(lib: &str, dir: &str, size: u64) -> (usize, f64, i64) {
    let ks = keys(dir, "trace.bin");
    let c = new_cache(lib, size);
    let mut h = 0;
    let t0 = Instant::now();
    for &k in ks.iter() {
        if c.get(k).is_some() {
            h += 1;
        } else {
            c.set(k, k);
        }
    }
    (ks.len(), t0.elapsed().as_secs_f64(), h)
}

fn memory(lib: &str) -> (usize, f64, i64) {
    let n = 1_000_000;
    let c = new_cache(lib, n as u64);
    let t0 = Instant::now();
    for i in 0..n {
        c.set(i, i);
    }
    let secs = t0.elapsed().as_secs_f64();
    let mut s = 0;
    for i in (0..n).step_by(1000) {
        if let Some(v) = c.get(i) {
            s += v;
        }
    }
    (n as usize, secs, s)
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let (lib, w, dir) = (a[1].as_str(), a[2].as_str(), a[3].as_str());
    let (ops, secs, check) = match w {
        "read1" => read(lib, dir, 1, 20_000_000, false),
        "read8" => read(lib, dir, 8, 10_000_000, false),
        "mixed8" => read(lib, dir, 8, 5_000_000, true),
        "write1" => write(lib, dir),
        "hits10k" => hits(lib, dir, 10_000),
        "hits100k" => hits(lib, dir, 100_000),
        "memory" => memory(lib),
        _ => panic!("unknown workload {w}"),
    };
    println!("{w}\t{ops}\t{secs:.6}\t0\t0\t{check}");
}
