//! The pool workloads with deadpool-postgres (Rust, on tokio's multi-threaded runtime):
//! 16 tasks share 8 connections. Best of 5 runs, in milliseconds.
//!
//!     PG_URL=postgres://user:pass@127.0.0.1:5432/db cargo run --release --bin pool

use deadpool_postgres::{Manager, ManagerConfig, Pool, RecyclingMethod};
use futures_util::future::try_join_all;
use std::time::Instant;
use tokio_postgres::NoTls;

type Res = Result<(), Box<dyn std::error::Error + Send + Sync>>;

async fn best<F, Fut>(name: &str, mut body: F)
where
    F: FnMut() -> Fut,
    Fut: std::future::Future<Output = Res>,
{
    let mut fastest = f64::MAX;
    for _ in 0..5 {
        let t = Instant::now();
        body().await.expect(name);
        fastest = fastest.min(t.elapsed().as_secs_f64());
    }
    println!("{} {:.1}", name, fastest * 1000.0);
}

async fn point(db: Pool, t: i32) -> Res {
    for k in 0..2000 {
        let i = t * 2000 + k;
        let c = db.get().await?;
        let st = c.prepare_cached("select $1::int + 1 as n").await?;
        let n: i32 = c.query_one(&st, &[&i]).await?.get(0);
        assert_eq!(n, i + 1);
    }
    Ok(())
}

async fn rows(db: Pool) -> Res {
    for _ in 0..200 {
        let c = db.get().await?;
        let st = c.prepare_cached("select i as id, 'item ' || i as name from generate_series(1, 100) i").await?;
        let all: Vec<(i32, String)> = c.query(&st, &[]).await?.iter().map(|r| (r.get(0), r.get(1))).collect();
        assert_eq!(all.len(), 100);
    }
    Ok(())
}

#[tokio::main(flavor = "multi_thread")]
async fn main() {
    let cfg: tokio_postgres::Config = std::env::var("PG_URL").unwrap().parse().unwrap();
    // `Fast`: a connection is given out again without a query to check it
    let mgr = Manager::from_config(cfg, NoTls, ManagerConfig { recycling_method: RecyclingMethod::Fast });
    let db = Pool::builder(mgr).max_size(8).build().unwrap();
    let warm: Vec<_> = (0..8).map(|_| db.get()).collect();
    for c in try_join_all(warm).await.unwrap() {
        c.batch_execute("select pg_sleep(0.01)").await.unwrap();
    }

    best("pool-point", || {
        let db = db.clone();
        async move {
            let ts = (0..16).map(|t| tokio::spawn(point(db.clone(), t)));
            for r in try_join_all(ts).await? {
                r?;
            }
            Ok(())
        }
    })
    .await;

    best("pool-rows", || {
        let db = db.clone();
        async move {
            let ts = (0..16).map(|_| tokio::spawn(rows(db.clone())));
            for r in try_join_all(ts).await? {
                r?;
            }
            Ok(())
        }
    })
    .await;
}
