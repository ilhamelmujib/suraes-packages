// The workloads of bench/README.md with tokio-postgres and pgvector-rust (binary both
// ways). One workload per run: `pgvbench <workload>`; prints `name ops seconds p50(µs)
// p99(µs) check`, tab-separated.
use futures_util::{pin_mut, TryStreamExt};
use pgvector::Vector;
use std::sync::{Arc, Mutex};
use std::time::Instant;
use tokio_postgres::binary_copy::BinaryCopyInWriter;
use tokio_postgres::types::{ToSql, Type};
use tokio_postgres::{Client, NoTls};

/// The same numbers in every client: a 64-bit LCG, the top 24 bits as a fraction - 0.5.
struct Gen(u64);

impl Gen {
    fn next(&mut self) -> f64 {
        self.0 = self.0.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
        ((self.0 >> 40) & 0xffffff) as f64 / 16777216.0 - 0.5
    }
    fn vector(&mut self, dim: usize) -> Vector {
        let v: Vec<f32> = (0..dim).map(|_| self.next() as f32).collect();
        Vector::from(v)
    }
}

fn quantile(xs: &[f64], q: f64) -> f64 {
    if xs.is_empty() {
        return 0.0;
    }
    let mut s = xs.to_vec();
    s.sort_by(|a, b| a.partial_cmp(b).unwrap());
    s[((s.len() - 1) as f64 * q).round() as usize]
}

fn report(name: &str, ops: usize, secs: f64, lat: &[f64], check: i64) {
    println!("{}\t{}\t{:.6}\t{:.0}\t{:.0}\t{}", name, ops, secs, (quantile(lat, 0.5) * 1e6).round(), (quantile(lat, 0.99) * 1e6).round(), check);
}

const INSERT: &str = "INSERT INTO bench_insert (embedding) VALUES ($1)";
const KNN: &str = "SELECT id FROM bench_knn ORDER BY embedding <=> $1 LIMIT 10";

async fn connect(url: &str) -> Client {
    let (c, conn) = tokio_postgres::connect(url, NoTls).await.unwrap();
    tokio::spawn(async move {
        let _ = conn.await;
    });
    c
}

#[tokio::main]
async fn main() {
    let url = std::env::var("PG_URL").unwrap_or("postgres://postgres:vec@127.0.0.1:15500/vec".into());
    let w = std::env::args().nth(1).unwrap();
    match w.as_str() {
        "insert1" => {
            let c = connect(&url).await;
            c.batch_execute("TRUNCATE bench_insert").await.unwrap();
            let st = c.prepare(INSERT).await.unwrap();
            let mut g = Gen(1);
            let n = 5000;
            let mut lat = Vec::with_capacity(n);
            let t0 = Instant::now();
            for _ in 0..n {
                let s = Instant::now();
                c.execute(&st, &[&g.vector(1536)]).await.unwrap();
                lat.push(s.elapsed().as_secs_f64());
            }
            report(&w, n, t0.elapsed().as_secs_f64(), &lat, n as i64);
        }
        "insert16" => {
            let first = connect(&url).await;
            first.batch_execute("TRUNCATE bench_insert").await.unwrap();
            let each = 500;
            let lats = Arc::new(Mutex::new(Vec::new()));
            let mut clients = Vec::new();
            for _ in 0..16 {
                clients.push(connect(&url).await);
            }
            let t0 = Instant::now();
            let mut tasks = Vec::new();
            for (k, c) in clients.into_iter().enumerate() {
                let lats = lats.clone();
                tasks.push(tokio::spawn(async move {
                    let st = c.prepare(INSERT).await.unwrap();
                    let mut g = Gen(k as u64 + 1);
                    let mut mine = Vec::with_capacity(each);
                    for _ in 0..each {
                        let s = Instant::now();
                        c.execute(&st, &[&g.vector(1536)]).await.unwrap();
                        mine.push(s.elapsed().as_secs_f64());
                    }
                    lats.lock().unwrap().extend(mine);
                }));
            }
            for t in tasks {
                t.await.unwrap();
            }
            let secs = t0.elapsed().as_secs_f64();
            report(&w, 16 * each, secs, &lats.lock().unwrap(), (16 * each) as i64);
        }
        "copy" => {
            let c = connect(&url).await;
            c.batch_execute("TRUNCATE bench_copy").await.unwrap();
            let vt = c.prepare("SELECT embedding FROM bench_copy LIMIT 0").await.unwrap().columns()[0].type_().clone();
            let mut g = Gen(7);
            let n = 50000;
            let t0 = Instant::now();
            let sink = c.copy_in("COPY bench_copy (id, embedding) FROM STDIN (FORMAT BINARY)").await.unwrap();
            let writer = BinaryCopyInWriter::new(sink, &[Type::INT8, vt]);
            pin_mut!(writer);
            for i in 0..n {
                let v = g.vector(768);
                let id = i as i64;
                let row: [&(dyn ToSql + Sync); 2] = [&id, &v];
                writer.as_mut().write(&row).await.unwrap();
            }
            let got = writer.finish().await.unwrap();
            report(&w, got as usize, t0.elapsed().as_secs_f64(), &[], got as i64);
        }
        "read" => {
            let c = connect(&url).await;
            let st = c.prepare("SELECT id, embedding FROM bench_read ORDER BY id").await.unwrap();
            let mut check = 0i64;
            let mut n = 0usize;
            let mut secs = 0.0;
            for _ in 0..2 {
                check = 0;
                n = 0;
                let t0 = Instant::now();
                let rows = c.query_raw(&st, std::iter::empty::<i64>()).await.unwrap();
                pin_mut!(rows);
                while let Some(row) = rows.try_next().await.unwrap() {
                    let v: Vector = row.get(1);
                    let s = v.as_slice();
                    check += (s[0] as f64 * 1e6).round() as i64 + s.len() as i64;
                    n += 1;
                }
                secs = t0.elapsed().as_secs_f64();
            }
            report(&w, n, secs, &[], check);
        }
        "knn" => {
            let c = connect(&url).await;
            let st = c.prepare(KNN).await.unwrap();
            let mut g = Gen(99);
            c.query(&st, &[&g.vector(128)]).await.unwrap();
            let n = 2000;
            let mut lat = Vec::with_capacity(n);
            let mut check = 0i64;
            let t0 = Instant::now();
            for _ in 0..n {
                let s = Instant::now();
                let rows = c.query(&st, &[&g.vector(128)]).await.unwrap();
                lat.push(s.elapsed().as_secs_f64());
                check += rows.len() as i64;
            }
            report(&w, n, t0.elapsed().as_secs_f64(), &lat, check);
        }
        "knn16" => {
            let each = 250;
            let lats = Arc::new(Mutex::new(Vec::new()));
            let total = Arc::new(Mutex::new(0i64));
            let mut clients = Vec::new();
            for _ in 0..16 {
                clients.push(connect(&url).await);
            }
            let t0 = Instant::now();
            let mut tasks = Vec::new();
            for (k, c) in clients.into_iter().enumerate() {
                let lats = lats.clone();
                let total = total.clone();
                tasks.push(tokio::spawn(async move {
                    let st = c.prepare(KNN).await.unwrap();
                    let mut g = Gen(1000 + k as u64);
                    let mut mine = Vec::with_capacity(each);
                    let mut got = 0i64;
                    for _ in 0..each {
                        let s = Instant::now();
                        let rows = c.query(&st, &[&g.vector(128)]).await.unwrap();
                        mine.push(s.elapsed().as_secs_f64());
                        got += rows.len() as i64;
                    }
                    lats.lock().unwrap().extend(mine);
                    *total.lock().unwrap() += got;
                }));
            }
            for t in tasks {
                t.await.unwrap();
            }
            let secs = t0.elapsed().as_secs_f64();
            let check = *total.lock().unwrap();
            report(&w, 16 * each, secs, &lats.lock().unwrap(), check);
        }
        "encode" => {
            let mut g = Gen(3);
            let v = g.vector(1536);
            let n = 20000;
            let mut check = 0i64;
            let t0 = Instant::now();
            for _ in 0..n {
                let mut b = bytes::BytesMut::new();
                v.to_sql(&Type::BYTEA, &mut b).unwrap();
                check += std::hint::black_box(b).len() as i64;
            }
            report(&w, n, t0.elapsed().as_secs_f64(), &[], check);
        }
        "decode" => {
            let mut g = Gen(3);
            let mut b = bytes::BytesMut::new();
            g.vector(1536).to_sql(&Type::BYTEA, &mut b).unwrap();
            let n = 20000;
            let mut check = 0i64;
            let t0 = Instant::now();
            for _ in 0..n {
                let v = <Vector as tokio_postgres::types::FromSql>::from_sql(&Type::BYTEA, &b).unwrap();
                check += std::hint::black_box(v).as_slice().len() as i64;
            }
            report(&w, n, t0.elapsed().as_secs_f64(), &[], check);
        }
        _ => panic!("unknown workload {}", w),
    }
}
