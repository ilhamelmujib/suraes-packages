// apalis-postgres on the workloads of bench/README.md: `jobsbench <workload>`.
// Prints `name ops secs p50µs p99µs check`.
use std::sync::atomic::{AtomicU64, AtomicUsize, Ordering};
use std::sync::OnceLock;
use std::time::{Duration, Instant};

use apalis::prelude::*;
use apalis_postgres::{Config, PostgresStorage};
use futures::stream;
use sqlx::postgres::PgPoolOptions;
use sqlx::PgPool;

static WORKED: AtomicUsize = AtomicUsize::new(0);
static TARGET: AtomicUsize = AtomicUsize::new(usize::MAX);
static STARTED_NS: AtomicU64 = AtomicU64::new(0);
static EPOCH: OnceLock<Instant> = OnceLock::new();

fn emit(name: &str, ops: usize, secs: f64, mut lat: Vec<f64>, check: i64) {
    lat.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let (mut p50, mut p99) = (0.0, 0.0);
    if !lat.is_empty() {
        p50 = lat[lat.len() / 2];
        p99 = lat[(lat.len() * 99 / 100).min(lat.len() - 1)];
    }
    println!("{name}\t{ops}\t{secs:.6}\t{:.0}\t{:.0}\t{check}", (p50 * 1e6f64).round(), (p99 * 1e6f64).round());
}

async fn noop(_n: usize, wrk: WorkerContext) -> Result<(), BoxDynError> {
    let e = EPOCH.get().unwrap();
    STARTED_NS.store(e.elapsed().as_nanos() as u64, Ordering::SeqCst);
    let n = WORKED.fetch_add(1, Ordering::SeqCst) + 1;
    if n >= TARGET.load(Ordering::SeqCst) {
        let _ = wrk.stop();
    }
    Ok(())
}

fn backend(pool: &PgPool) -> PostgresStorage<usize> {
    PostgresStorage::new(pool).with_config(Config::default().queue("bench").batch_size(100))
}

async fn count(pool: &PgPool, sql: &'static str) -> i64 {
    let (n,): (i64,) = sqlx::query_as(sql).fetch_one(pool).await.unwrap();
    n
}

const ALL: &str = "SELECT count(*) FROM apalis.jobs";
const DONE: &str = "SELECT count(*) FROM apalis.jobs WHERE status = 'Done'";

async fn push_batches(pool: &PgPool, batches: usize) {
    let mut b = backend(pool);
    for k in 0..batches {
        let mut items = stream::iter((0..1000).map(move |i| k * 1000 + i));
        b.push_stream(&mut items).await.unwrap();
    }
}

#[tokio::main]
async fn main() {
    EPOCH.set(Instant::now()).unwrap();
    let what = std::env::args().nth(1).unwrap();
    let url = std::env::var("PG_URL").unwrap();
    let pool = PgPoolOptions::new().max_connections(120).connect(&url).await.unwrap();
    PostgresStorage::setup(&pool).await.unwrap();
    sqlx::query("TRUNCATE apalis.jobs CASCADE").execute(&pool).await.unwrap();
    sqlx::query("DELETE FROM apalis.workers").execute(&pool).await.unwrap();
    let worker = |pool: &PgPool| {
        let b = PostgresStorage::new(pool).with_config(Config::default().queue("bench").batch_size(100)).with_pubsub();
        WorkerBuilder::new(format!("bench-{}", std::process::id())).backend(b).concurrency(100).parallelize(tokio::spawn).build(noop)
    };
    match what.as_str() {
        "insert1" => {
            let mut b = backend(&pool);
            let mut lat = Vec::with_capacity(5000);
            let t0 = Instant::now();
            for i in 0..5000 {
                let a = Instant::now();
                b.push(i).await.unwrap();
                lat.push(a.elapsed().as_secs_f64());
            }
            emit("insert1", 5000, t0.elapsed().as_secs_f64(), lat, count(&pool, ALL).await);
        }
        "insert16" => {
            let t0 = Instant::now();
            let mut hs = Vec::new();
            for _ in 0..16 {
                let pool = pool.clone();
                hs.push(tokio::spawn(async move {
                    let mut b = backend(&pool);
                    let mut mine = Vec::with_capacity(1000);
                    for i in 0..1000 {
                        let a = Instant::now();
                        b.push(i).await.unwrap();
                        mine.push(a.elapsed().as_secs_f64());
                    }
                    mine
                }));
            }
            let mut lat = Vec::new();
            for h in hs {
                lat.extend(h.await.unwrap());
            }
            emit("insert16", 16000, t0.elapsed().as_secs_f64(), lat, count(&pool, ALL).await);
        }
        "insertMany" => {
            let t0 = Instant::now();
            push_batches(&pool, 100).await;
            emit("insertMany", 100000, t0.elapsed().as_secs_f64(), vec![], count(&pool, ALL).await);
        }
        "work" => {
            push_batches(&pool, 50).await;
            TARGET.store(50000, Ordering::SeqCst);
            let t0 = Instant::now();
            worker(&pool).run().await.unwrap();
            emit("work", 50000, t0.elapsed().as_secs_f64(), vec![], count(&pool, DONE).await);
        }
        "latency" => {
            TARGET.store(300, Ordering::SeqCst);
            let w = tokio::spawn(worker(&pool).run());
            tokio::time::sleep(Duration::from_millis(500)).await;
            let mut b = backend(&pool);
            let e = *EPOCH.get().unwrap();
            let mut lat = Vec::with_capacity(300);
            let t0 = Instant::now();
            for i in 0..300 {
                let before = WORKED.load(Ordering::SeqCst);
                let a = e.elapsed().as_nanos() as u64;
                b.push(i).await.unwrap();
                while WORKED.load(Ordering::SeqCst) == before {
                    tokio::task::yield_now().await;
                }
                lat.push((STARTED_NS.load(Ordering::SeqCst).saturating_sub(a)) as f64 / 1e9);
                if std::env::var("BENCH_DEBUG").is_ok() { eprintln!("{i} {:?}", lat.last()); }
            }
            let secs = t0.elapsed().as_secs_f64();
            w.await.unwrap().unwrap();
            emit("latency", 300, secs, lat, count(&pool, DONE).await);
        }
        "mixed" => {
            TARGET.store(40000, Ordering::SeqCst);
            let w = tokio::spawn(worker(&pool).run());
            let t0 = Instant::now();
            let mut hs = Vec::new();
            for _ in 0..4 {
                let pool = pool.clone();
                hs.push(tokio::spawn(async move {
                    let mut b = backend(&pool);
                    for i in 0..10000 {
                        b.push(i).await.unwrap();
                    }
                }));
            }
            for h in hs {
                h.await.unwrap();
            }
            w.await.unwrap().unwrap();
            emit("mixed", 40000, t0.elapsed().as_secs_f64(), vec![], count(&pool, DONE).await);
        }
        other => panic!("unknown workload {other}"),
    }
}
