//! The postgres package's workloads with tokio-postgres (Rust): best of 5 runs, in
//! milliseconds.
//!
//!     PG_URL=postgres://user:pass@127.0.0.1:5432/db cargo run --release

use futures_util::{future::try_join_all, pin_mut, TryStreamExt};
use std::time::Instant;
use tokio_postgres::binary_copy::BinaryCopyInWriter;
use tokio_postgres::types::{ToSql, Type};
use tokio_postgres::{Client, Error, NoTls};

const ROWS_SQL: &str = "select i as id, 'item ' || i as name, i * 1.5::float8 as price, i % 2 = 0 as ok from generate_series(1, 100000) i";
const INSERT_SQL: &str = "insert into bench_items values ($1, $2, $3, $4)";

async fn best<F, Fut>(name: &str, mut body: F)
where
    F: FnMut() -> Fut,
    Fut: std::future::Future<Output = Result<(), Error>>,
{
    let mut fastest = f64::MAX;
    for _ in 0..5 {
        let t = Instant::now();
        body().await.expect(name);
        fastest = fastest.min(t.elapsed().as_secs_f64());
    }
    println!("{} {:.1}", name, fastest * 1000.0);
}

async fn rows_named(db: &Client) -> Result<(), Error> {
    for _ in 0..10 {
        let rows = db.query(ROWS_SQL, &[]).await?;
        let mut sum: i64 = 0;
        for r in &rows {
            sum += r.get::<_, i32>("id") as i64;
            let _: &str = r.get("name");
            let _: f64 = r.get("price");
            let _: bool = r.get("ok");
        }
        assert_eq!(sum, 5000050000);
    }
    Ok(())
}

#[tokio::main(flavor = "current_thread")]
async fn main() -> Result<(), Error> {
    let url = std::env::var("PG_URL").expect("PG_URL");
    let (db, conn) = tokio_postgres::connect(&url, NoTls).await?;
    tokio::spawn(async move {
        if let Err(e) = conn.await {
            eprintln!("connection: {e}");
        }
    });
    db.batch_execute("drop table if exists bench_items; create table bench_items (id int, name text, price float8, ok bool)").await?;
    let db = &db;

    let point = db.prepare("select $1::int + 1 as n").await?;
    best("point", || async {
        for i in 0..20000i32 {
            let r = db.query_one(&point, &[&i]).await?;
            assert_eq!(r.get::<_, i32>(0), i + 1);
        }
        Ok(())
    })
    .await;

    let rows_stmt = db.prepare(ROWS_SQL).await?;
    // rows as they arrive, by position
    best("rows", || async {
        for _ in 0..10 {
            let stream = db.query_raw(&rows_stmt, std::iter::empty::<i32>()).await?;
            pin_mut!(stream);
            let mut sum: i64 = 0;
            while let Some(r) = stream.try_next().await? {
                sum += r.get::<_, i32>(0) as i64;
                let _: &str = r.get(1);
                let _: f64 = r.get(2);
                let _: bool = r.get(3);
            }
            assert_eq!(sum, 5000050000);
        }
        Ok(())
    })
    .await;

    // all rows first, by position
    best("rows-all", || async {
        for _ in 0..10 {
            let rows = db.query(&rows_stmt, &[]).await?;
            let mut sum: i64 = 0;
            for r in &rows {
                sum += r.get::<_, i32>(0) as i64;
                let _: &str = r.get(1);
                let _: f64 = r.get(2);
                let _: bool = r.get(3);
            }
            assert_eq!(sum, 5000050000);
        }
        Ok(())
    })
    .await;

    // all rows first, each value by its column's name
    best("rows-named", || rows_named(db)).await;

    let ins = db.prepare(INSERT_SQL).await?;
    best("insert", || async {
        db.batch_execute("truncate bench_items; begin").await?;
        for i in 0..10000i32 {
            let name = format!("item {i}");
            let price = i as f64 * 1.5;
            let ok = i % 2 == 0;
            db.execute(&ins, &[&i, &name, &price, &ok]).await?;
        }
        db.batch_execute("commit").await
    })
    .await;

    // 1,000 statements in flight at once: tokio-postgres sends them in one go
    best("pipeline", || async {
        db.batch_execute("truncate bench_items").await?;
        for b in 0..10i32 {
            let vals: Vec<(i32, String, f64, bool)> = (0..1000)
                .map(|j| {
                    let i = b * 1000 + j;
                    (i, format!("item {i}"), i as f64 * 1.5, i % 2 == 0)
                })
                .collect();
            let futs = vals.iter().map(|(i, n, p, o)| {
                let params: [&(dyn ToSql + Sync); 4] = [i, n, p, o];
                db.execute_raw(&ins, params)
            });
            try_join_all(futs).await?;
        }
        Ok(())
    })
    .await;

    // the binary format
    best("copy", || async {
        db.batch_execute("truncate bench_items").await?;
        let sink = db.copy_in("copy bench_items (id, name, price, ok) from stdin binary").await?;
        let w = BinaryCopyInWriter::new(sink, &[Type::INT4, Type::TEXT, Type::FLOAT8, Type::BOOL]);
        pin_mut!(w);
        for i in 0..200000i32 {
            let name = format!("item {i}");
            let price = i as f64 * 1.5;
            let ok = i % 2 == 0;
            w.as_mut().write(&[&i, &name, &price, &ok]).await?;
        }
        let n = w.finish().await?;
        assert_eq!(n, 200000);
        Ok(())
    })
    .await;
    db.batch_execute("drop table bench_items").await?;
    Ok(())
}
