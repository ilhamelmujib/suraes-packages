// The `mysql` crate (sync) on the workloads of bench/README.md: prepared statements,
// one connection, and LOAD DATA LOCAL INFILE from a handler.
use mysql::prelude::*;
use mysql::*;
use std::io::Write;
use std::time::Instant;

struct Item {
    id: i32,
    name: String,
    price: f64,
    ok: bool,
}

fn best(only: &str, name: &str, mut f: impl FnMut()) {
    if !only.is_empty() && only != name {
        return;
    }
    let mut fastest = f64::MAX;
    for _ in 0..5 {
        let t = Instant::now();
        f();
        fastest = fastest.min(t.elapsed().as_secs_f64());
    }
    println!("{} {:.1}", name, fastest * 1000.0);
}

fn env(k: &str, d: &str) -> String {
    std::env::var(k).ok().filter(|v| !v.is_empty()).unwrap_or(d.to_string())
}

fn main() {
    let opts = OptsBuilder::new()
        .ip_or_hostname(Some(env("MYSQL_HOST", "127.0.0.1")))
        .tcp_port(env("MYSQL_PORT", "3306").parse().unwrap())
        .user(Some(env("MYSQL_USER", "root")))
        .pass(Some(env("MYSQL_PASSWORD", "")))
        .db_name(Some(env("MYSQL_DB", "bench")))
        .prefer_socket(false)
        .local_infile_handler(Some(LocalInfileHandler::new(|_name, writer| {
            let mut buf = Vec::with_capacity(1 << 16);
            for i in 0..200000 {
                write!(buf, "{}\titem {}\t{}\t{}\n", i, i, i as f64 * 1.5, if i % 2 == 0 { 1 } else { 0 }).unwrap();
                if buf.len() > (1 << 16) - 128 {
                    writer.write_all(&buf)?;
                    buf.clear();
                }
            }
            writer.write_all(&buf)
        })));
    let mut conn = Conn::new(opts).unwrap();
    let only = std::env::var("ONLY").unwrap_or_default();
    let only = only.as_str();

    let point = conn.prep("select ? + 1 as n").unwrap();
    best(only, "point", || {
        for i in 0..20000i64 {
            let n: Option<i64> = conn.exec_first(&point, (i,)).unwrap();
            assert_eq!(n, Some(i + 1));
        }
    });

    let rows = conn.prep("select id, name, price, ok from bench_rows").unwrap();
    // rows as they arrive: the result's iterator, each value read by position
    best(only, "rows", || {
        for _ in 0..10 {
            let mut sum = 0i64;
            let result = conn.exec_iter(&rows, ()).unwrap();
            for row in result {
                let row = row.unwrap();
                let id: i32 = row.get(0).unwrap();
                // the bytes the row already holds: no String made
                let name = row.as_ref(1).unwrap();
                let price: f64 = row.get(2).unwrap();
                let ok: bool = row.get(3).unwrap();
                std::hint::black_box((&name, price, ok));
                sum += id as i64;
            }
            assert_eq!(sum, 5000050000);
        }
    });

    best(only, "rows-all", || {
        for _ in 0..10 {
            let items: Vec<Item> = conn
                .exec_map(&rows, (), |(id, name, price, ok): (i32, String, f64, bool)| Item { id, name, price, ok })
                .unwrap();
            let sum: i64 = items.iter().map(|i| i.id as i64).sum();
            std::hint::black_box(items.iter().map(|i| (&i.name, i.price, i.ok)).count());
            assert_eq!(sum, 5000050000);
        }
    });

    // by name: Row::get with the column's name looks it up in the columns each time
    best(only, "rows-named", || {
        for _ in 0..10 {
            let mut sum = 0i64;
            let result = conn.exec_iter(&rows, ()).unwrap();
            for row in result {
                let row = row.unwrap();
                let id: i32 = row.get("id").unwrap();
                // the bytes the row holds, found by name like Row::get does: no String made
                let at = row.columns_ref().iter().position(|c| c.name_str() == "name").unwrap();
                let name = row.as_ref(at).unwrap();
                let price: f64 = row.get("price").unwrap();
                let ok: bool = row.get("ok").unwrap();
                std::hint::black_box((&name, price, ok));
                sum += id as i64;
            }
            assert_eq!(sum, 5000050000);
        }
    });

    let ins = conn.prep("insert into bench_items values (?, ?, ?, ?)").unwrap();
    best(only, "insert", || {
        conn.query_drop("truncate bench_items").unwrap();
        let mut tx = conn.start_transaction(TxOpts::default()).unwrap();
        for i in 0..10000i32 {
            tx.exec_drop(&ins, (i, format!("item {}", i), i as f64 * 1.5, i % 2 == 0)).unwrap();
        }
        tx.commit().unwrap();
    });

    // exec_batch runs the statement once per set of parameters, a round trip each
    best(only, "batch", || {
        conn.query_drop("truncate bench_items").unwrap();
        let mut tx = conn.start_transaction(TxOpts::default()).unwrap();
        for b in 0..10i32 {
            tx.exec_batch(&ins, (0..1000i32).map(|j| {
                let i = b * 1000 + j;
                (i, format!("item {}", i), i as f64 * 1.5, i % 2 == 0)
            }))
            .unwrap();
        }
        tx.commit().unwrap();
    });

    best(only, "load", || {
        conn.query_drop("truncate bench_items").unwrap();
        conn.query_drop("load data local infile 'rows' into table bench_items character set binary fields terminated by '\\t' lines terminated by '\\n'").unwrap();
        assert_eq!(conn.affected_rows(), 200000);
    });
}
