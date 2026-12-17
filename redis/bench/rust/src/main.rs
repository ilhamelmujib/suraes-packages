//! redis-rs (sync connection) on the workloads of bench/README.md.
use redis::Commands;
use std::collections::HashMap;
use std::time::Instant;

fn best(name: &str, mut body: impl FnMut()) {
    let mut fastest = f64::MAX;
    for _ in 0..5 {
        let t = Instant::now();
        body();
        fastest = fastest.min(t.elapsed().as_secs_f64());
    }
    println!("{} {:.1}", name, fastest * 1000.0);
}

fn main() {
    let addr = std::env::var("REDIS_ADDR").unwrap_or("127.0.0.1:6379".into());
    let client = redis::Client::open(format!("redis://{}/", addr)).unwrap();
    let mut db = client.get_connection().unwrap();
    let _: () = redis::cmd("FLUSHDB").query(&mut db).unwrap();
    let value = "0123456789abcdef";
    let v32 = format!("{}{}", value, value);
    let keys: Vec<String> = (0..1000).map(|i| format!("m{}", i)).collect();
    let pairs: Vec<(String, String)> = keys.iter().map(|k| (k.clone(), v32.clone())).collect();
    let _: () = db.mset(&pairs).unwrap();
    let _: () = db.set("big", vec![b'x'; 1048576]).unwrap();
    let h: Vec<(String, String)> = (0..100).map(|i| (format!("f{}", i), format!("value {}", i))).collect();
    let _: () = db.hset_multiple("h", &h).unwrap();
    let l: Vec<String> = (0..1000).map(|i| format!("item {}", i)).collect();
    let _: () = db.rpush("l", &l).unwrap();

    best("set", || {
        for i in 0..20000 {
            let _: () = db.set(format!("k{}", i % 100), value).unwrap();
        }
    });
    best("get", || {
        for i in 0..20000 {
            let v: Option<String> = db.get(format!("k{}", i % 100)).unwrap();
            assert!(v.is_some());
        }
    });
    best("mget", || {
        for _ in 0..200 {
            let vs: Vec<Option<String>> = db.mget(&keys).unwrap();
            assert_eq!(vs.len(), 1000);
        }
    });
    best("pipeline", || {
        for _ in 0..10 {
            let mut p = redis::pipe();
            for _ in 0..10000 {
                p.incr("counter", 1);
            }
            let rs: Vec<i64> = p.query(&mut db).unwrap();
            assert_eq!(rs.len(), 10000);
        }
    });
    best("big", || {
        for _ in 0..200 {
            let b: Vec<u8> = db.get("big").unwrap();
            assert_eq!(b.len(), 1048576);
        }
    });
    best("hgetall", || {
        for _ in 0..2000 {
            let m: HashMap<String, String> = db.hgetall("h").unwrap();
            assert_eq!(m.len(), 100);
        }
    });
    best("lrange", || {
        for _ in 0..1000 {
            let vs: Vec<String> = db.lrange("l", 0, -1).unwrap();
            assert_eq!(vs.len(), 1000);
        }
    });
}
