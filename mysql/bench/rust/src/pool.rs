// The pool workloads with mysql_async's Pool on tokio's multi-threaded runtime: 16 tasks
// share 8 connections. Best of 5 runs, in milliseconds.
use mysql_async::prelude::*;
use mysql_async::*;
use std::time::Instant;

fn env(k: &str, d: &str) -> String {
    std::env::var(k).ok().filter(|v| !v.is_empty()).unwrap_or(d.to_string())
}

async fn best<F, Fut>(name: &str, mut body: F)
where
    F: FnMut() -> Fut,
    Fut: std::future::Future<Output = ()>,
{
    let mut fastest = f64::MAX;
    for _ in 0..5 {
        let t = Instant::now();
        body().await;
        fastest = fastest.min(t.elapsed().as_secs_f64());
    }
    println!("{} {:.1}", name, fastest * 1000.0);
}

#[tokio::main]
async fn main() {
    let opts = OptsBuilder::default()
        .ip_or_hostname(env("MYSQL_HOST", "127.0.0.1"))
        .tcp_port(env("MYSQL_PORT", "3306").parse().unwrap())
        .user(Some(env("MYSQL_USER", "root")))
        .pass(Some(env("MYSQL_PASSWORD", "")))
        .db_name(Some(env("MYSQL_DB", "bench")))
        .pool_opts(PoolOpts::default().with_constraints(PoolConstraints::new(8, 8).unwrap()));
    let pool = Pool::new(opts);
    // every connection opened before the clock starts
    let mut warm = Vec::new();
    for _ in 0..8 {
        let pool = pool.clone();
        warm.push(tokio::spawn(async move {
            let mut c = pool.get_conn().await.unwrap();
            c.query_drop("select sleep(0.01)").await.unwrap();
        }));
    }
    for w in warm {
        w.await.unwrap();
    }

    best("pool-point", || async {
        let mut tasks = Vec::new();
        for t in 0..16i64 {
            let pool = pool.clone();
            tasks.push(tokio::spawn(async move {
                for k in 0..2000i64 {
                    let i = t * 2000 + k;
                    let mut c = pool.get_conn().await.unwrap();
                    let n: Option<i64> = c.exec_first("select ? + 1 as n", (i,)).await.unwrap();
                    assert_eq!(n, Some(i + 1));
                }
            }));
        }
        for t in tasks {
            t.await.unwrap();
        }
    })
    .await;

    best("pool-rows", || async {
        let mut tasks = Vec::new();
        for _ in 0..16 {
            let pool = pool.clone();
            tasks.push(tokio::spawn(async move {
                for _ in 0..200 {
                    let mut c = pool.get_conn().await.unwrap();
                    let items: Vec<(i32, String)> = c.exec("select id, name from bench_rows where id <= 100", ()).await.unwrap();
                    assert_eq!(items.len(), 100);
                }
            }));
        }
        for t in tasks {
            t.await.unwrap();
        }
    })
    .await;
    pool.disconnect().await.unwrap();
}
