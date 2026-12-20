// The benchmark workloads for klickhouse (native protocol), the same as ../go/main.go and
// ../suraes/src/main.sur: `chbench <workload>` prints `RESULT workload=… n=… secs=… check=…`.
//
// klickhouse chooses compression when it is built, and 0.17.0 builds only with it: every
// block is LZ4-compressed, so only the `-lz4` scans and inserts are run (and `select1`,
// whose answer is one tiny block). klickhouse has no ping, so `ping` is not run here.
use futures_util::StreamExt;
use klickhouse::block::{Block, BlockInfo};
use klickhouse::{Client, ClientOptions, DateTime, IndexMap, Type, Tz, Value};
use std::time::Instant;

const SCAN_U64: u64 = 10_000_000;
const SCAN_MIXED: u64 = 1_000_000;
const INSERT_U64_BLOCK: usize = 1_000_000;
const INSERT_U64_BLOCKS: usize = 10;
const INSERT_MIXED_BLOCK: usize = 100_000;
const INSERT_MIXED_BLOCKS: usize = 10;
const SELECTS: usize = 10_000;
const PAR_TASKS: usize = 16;
const PAR_EACH: usize = 1_000;

fn report(w: &str, n: u64, secs: f64, check: u64) {
    println!("RESULT workload={w} n={n} secs={secs} check={check}");
}

async fn dial() -> Client {
    let addr = std::env::var("CH_ADDR").unwrap_or_else(|_| "127.0.0.1:19000".to_string());
    let o = ClientOptions {
        password: std::env::var("CH_PASSWORD").unwrap_or_default(),
        ..ClientOptions::default()
    };
    Client::connect(addr, o).await.expect("connect")
}

fn as_u64(v: &Value) -> u64 {
    match v {
        Value::UInt64(x) => *x,
        Value::UInt8(x) => *x as u64,
        _ => panic!("not an integer: {v:?}"),
    }
}

async fn select_one(c: &Client) -> u64 {
    let mut s = c.query_raw("SELECT 1", None).await.expect("query");
    let mut v = 0;
    while let Some(b) = s.next().await {
        let b = b.expect("block");
        if let Some(col) = b.column_data.values().next() {
            for x in col {
                v += as_u64(x);
            }
        }
    }
    v
}

fn block(cols: Vec<(&str, Type, Vec<Value>)>) -> Block {
    let rows = cols[0].2.len() as u64;
    let mut column_types = IndexMap::new();
    let mut column_data = IndexMap::new();
    for (name, t, data) in cols {
        column_types.insert(name.to_string(), t);
        column_data.insert(name.to_string(), data);
    }
    Block { info: BlockInfo::default(), rows, column_types, column_data }
}

fn mixed_block(k: usize) -> Block {
    let n = INSERT_MIXED_BLOCK;
    let (mut ids, mut names, mut ts, mut score, mut tags) =
        (Vec::with_capacity(n), Vec::with_capacity(n), Vec::with_capacity(n), Vec::with_capacity(n), Vec::with_capacity(n));
    for i in 0..n {
        let v = k * n + i;
        ids.push(Value::UInt64(v as u64));
        names.push(Value::String(format!("name-{v}").into_bytes()));
        ts.push(Value::DateTime(DateTime(Tz::UTC, (1_700_000_000 + v) as u32)));
        score.push(if v % 3 == 0 { Value::Null } else { Value::Float64(v as f64 / 3.0) });
        tags.push(Value::Array(vec![Value::String(format!("t{}", v % 100).into_bytes()), Value::String(b"x".to_vec())]));
    }
    block(vec![
        ("id", Type::UInt64, ids),
        ("name", Type::String, names),
        ("ts", Type::DateTime(Tz::UTC), ts),
        ("score", Type::Nullable(Box::new(Type::Float64)), score),
        ("tags", Type::Array(Box::new(Type::String)), tags),
    ])
}

async fn insert(c: &Client, table: &str, blocks: Vec<Block>) {
    let q = format!("INSERT INTO {table} FORMAT native");
    let mut s = c
        .insert_native_raw(q.as_str(), futures_util::stream::iter(blocks), None)
        .await
        .expect("insert");
    while let Some(b) = s.next().await {
        b.expect("insert answer");
    }
}

#[tokio::main(flavor = "multi_thread")]
async fn main() {
    let w = std::env::args().nth(1).unwrap_or_else(|| "select1".to_string());
    if (w.starts_with("scan") || w.starts_with("insert")) && !w.ends_with("-lz4") {
        eprintln!("{w}: klickhouse compresses every block; run {w}-lz4");
        std::process::exit(2);
    }
    if w == "par-select1" {
        let mut cs = Vec::new();
        for _ in 0..PAR_TASKS {
            cs.push(dial().await);
        }
        let t0 = Instant::now();
        let mut hs = Vec::new();
        for c in cs {
            hs.push(tokio::spawn(async move {
                let mut s = 0;
                for _ in 0..PAR_EACH {
                    s += select_one(&c).await;
                }
                s
            }));
        }
        let mut s = 0;
        for h in hs {
            s += h.await.unwrap();
        }
        assert_eq!(s as usize, PAR_TASKS * PAR_EACH);
        report(&w, (PAR_TASKS * PAR_EACH) as u64, t0.elapsed().as_secs_f64(), 0);
        return;
    }
    let c = dial().await;
    match w.as_str() {
        "select1" => {
            let mut s = 0;
            let t0 = Instant::now();
            for _ in 0..SELECTS {
                s += select_one(&c).await;
            }
            report(&w, SELECTS as u64, t0.elapsed().as_secs_f64(), s);
        }
        "scan-u64" | "scan-u64-lz4" => {
            let (mut sum, mut rows) = (0u64, 0u64);
            let t0 = Instant::now();
            let q = format!("SELECT number FROM system.numbers LIMIT {SCAN_U64}");
            let mut s = c.query_raw(q.as_str(), None).await.expect("query");
            while let Some(b) = s.next().await {
                let b = b.expect("block");
                let Some(col) = b.column_data.get("number") else { continue };
                for v in col {
                    sum = sum.wrapping_add(as_u64(v));
                }
                rows += b.rows;
            }
            report(&w, rows, t0.elapsed().as_secs_f64(), sum);
        }
        "scan-mixed" | "scan-mixed-lz4" => {
            let (mut check, mut rows) = (0u64, 0u64);
            let t0 = Instant::now();
            let q = format!("SELECT number AS id, toString(number) AS name, toDateTime(1700000000 + number, 'UTC') AS ts, if(number % 3 = 0, NULL, number / 3) AS score, [toString(number % 100), 'x'] AS tags FROM numbers({SCAN_MIXED})");
            let mut st = c.query_raw(q.as_str(), None).await.expect("query");
            while let Some(b) = st.next().await {
                let b = b.expect("block");
                if b.rows == 0 {
                    continue;
                }
                let mut s = 0u64;
                let (ids, names, ts, score, tags) =
                    (&b.column_data["id"], &b.column_data["name"], &b.column_data["ts"], &b.column_data["score"], &b.column_data["tags"]);
                for i in 0..b.rows as usize {
                    s = s.wrapping_add(as_u64(&ids[i]));
                    if let Value::DateTime(d) = &ts[i] {
                        s = s.wrapping_add(d.1 as u64);
                    }
                    if let Value::Float64(f) = &score[i] {
                        s = s.wrapping_add(*f as i64 as u64);
                    }
                }
                // the lengths of the strings and of the array elements
                for v in names {
                    if let Value::String(x) = v {
                        s += x.len() as u64;
                    }
                }
                for v in tags {
                    if let Value::Array(xs) = v {
                        for x in xs {
                            if let Value::String(x) = x {
                                s += x.len() as u64 + 1;
                            }
                        }
                    }
                }
                check = check.wrapping_add(s);
                rows += b.rows;
            }
            report(&w, rows, t0.elapsed().as_secs_f64(), check);
        }
        "insert-u64" | "insert-u64-lz4" => {
            c.execute("CREATE TABLE IF NOT EXISTS bench_u64 (x UInt64) ENGINE = Null").await.expect("create");
            let blocks: Vec<Block> = (0..INSERT_U64_BLOCKS)
                .map(|k| block(vec![("x", Type::UInt64, (0..INSERT_U64_BLOCK).map(|i| Value::UInt64((k * INSERT_U64_BLOCK + i) as u64)).collect())]))
                .collect();
            let t0 = Instant::now();
            insert(&c, "bench_u64", blocks).await;
            report(&w, (INSERT_U64_BLOCK * INSERT_U64_BLOCKS) as u64, t0.elapsed().as_secs_f64(), 0);
        }
        "insert-mixed" | "insert-mixed-lz4" => {
            c.execute("CREATE TABLE IF NOT EXISTS bench_mixed (id UInt64, name String, ts DateTime('UTC'), score Nullable(Float64), tags Array(String)) ENGINE = Null")
                .await
                .expect("create");
            let blocks: Vec<Block> = (0..INSERT_MIXED_BLOCKS).map(mixed_block).collect();
            let t0 = Instant::now();
            insert(&c, "bench_mixed", blocks).await;
            report(&w, (INSERT_MIXED_BLOCK * INSERT_MIXED_BLOCKS) as u64, t0.elapsed().as_secs_f64(), 0);
        }
        _ => {
            eprintln!("unknown workload {w}");
            std::process::exit(2);
        }
    }
}
