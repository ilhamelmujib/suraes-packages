// The workloads of ../RESULTS.md with rusqlite. One process runs them all and prints
// "name ms checksum".
use rusqlite::{params, Connection, OpenFlags};
use std::time::Instant;

const ROWS: i64 = 1_000_000;
const POINTS: i64 = 100_000;
const INSERTS: i64 = 100_000;
const OPENS: usize = 2000;
const TASKS: usize = 8;
const PER_TASK: i64 = 25_000;

const FILL: &str = "with recursive c(i) as (select 1 union all select i+1 from c where i < 1000000) \
    insert into t select i, (i*7)%1000, i*0.5, 'row-'||i from c";
const SCHEMA: &str = "(id integer primary key, n integer not null, x real not null, s text not null)";

struct Rec {
    id: i64,
    n: i64,
    x: f64,
    s: String,
}

fn report(name: &str, t0: Instant, check: i64) {
    println!("{} {:.1} {}", name, t0.elapsed().as_secs_f64() * 1000.0, check);
}

fn main() -> rusqlite::Result<()> {
    println!("# sqlite {}", rusqlite::version());
    let db = Connection::open_in_memory()?;
    db.execute_batch(&format!("create table t {}", SCHEMA))?;
    db.execute_batch(FILL)?;

    // point
    let t0 = Instant::now();
    let mut sum = 0i64;
    {
        let mut st = db.prepare_cached("select n, x, s from t where id = ?")?;
        for i in 0..POINTS {
            sum += st.query_row([(i * 7919) % ROWS + 1], |r| {
                let n: i64 = r.get(0)?;
                let x: f64 = r.get(1)?;
                let s: String = r.get(2)?;
                Ok(n + x as i64 + s.len() as i64)
            })?;
        }
    }
    report("point", t0, sum);

    // point-sql: by SQL each time, the statement from the connection's cache
    let t0 = Instant::now();
    let mut sum = 0i64;
    for i in 0..POINTS {
        let mut st = db.prepare_cached("select n, x, s from t where id = ?")?;
        sum += st.query_row([(i * 7919) % ROWS + 1], |r| {
            let n: i64 = r.get(0)?;
            let x: f64 = r.get(1)?;
            let s: String = r.get(2)?;
            Ok(n + x as i64 + s.len() as i64)
        })?;
    }
    report("point-sql", t0, sum);

    // insert
    db.execute_batch(&format!("create table u {}", SCHEMA))?;
    let t0 = Instant::now();
    {
        let tx = db.unchecked_transaction()?;
        {
            let mut st = tx.prepare_cached("insert into u (id, n, x, s) values (?, ?, ?, ?)")?;
            for i in 0..INSERTS {
                st.execute(params![i + 1, i % 1000, i as f64 * 0.5, format!("row-{}", i)])?;
            }
        }
        tx.commit()?;
    }
    report("insert", t0, INSERTS);

    // insert-sql: by SQL each time, the statement from the connection's cache
    db.execute_batch(&format!("create table v {}", SCHEMA))?;
    let t0 = Instant::now();
    {
        let tx = db.unchecked_transaction()?;
        for i in 0..INSERTS {
            tx.prepare_cached("insert into v (id, n, x, s) values (?, ?, ?, ?)")?
                .execute(params![i + 1, i % 1000, i as f64 * 0.5, format!("row-{}", i)])?;
        }
        tx.commit()?;
    }
    report("insert-sql", t0, INSERTS);

    // scan
    let t0 = Instant::now();
    let mut sum = 0i64;
    {
        let mut st = db.prepare("select id, n, x, s from t")?;
        let mut rows = st.query([])?;
        while let Some(r) = rows.next()? {
            let id: i64 = r.get(0)?;
            let n: i64 = r.get(1)?;
            let x: f64 = r.get(2)?;
            let s: String = r.get(3)?;
            sum += id + n + x as i64 + s.len() as i64;
        }
    }
    report("scan", t0, sum);

    // structs
    let t0 = Instant::now();
    let recs: Vec<Rec> = {
        let mut st = db.prepare("select id, n, x, s from t")?;
        let it = st.query_map([], |r| {
            Ok(Rec { id: r.get("id")?, n: r.get("n")?, x: r.get("x")?, s: r.get("s")? })
        })?;
        it.collect::<rusqlite::Result<Vec<_>>>()?
    };
    let mut sum = 0i64;
    for r in &recs {
        sum += r.id + r.n + r.x as i64 + r.s.len() as i64;
    }
    drop(recs);
    report("structs", t0, sum);

    // aggregate
    let t0 = Instant::now();
    let mut sum = 0i64;
    {
        let mut st = db.prepare("select n, count(*), sum(x), avg(id) from t group by n order by n")?;
        let mut rows = st.query([])?;
        while let Some(r) = rows.next()? {
            let n: i64 = r.get(0)?;
            let c: i64 = r.get(1)?;
            let s: f64 = r.get(2)?;
            sum += n + c + s as i64;
        }
    }
    report("aggregate", t0, sum);

    // open
    let path = "/tmp/sqlite-bench-rust.db";
    let _ = std::fs::remove_file(path);
    {
        let f = Connection::open(path)?;
        f.execute_batch(&format!("create table t {}", SCHEMA))?;
        f.execute_batch(FILL)?;
    }
    let t0 = Instant::now();
    let mut sum = 0i64;
    for _ in 0..OPENS {
        let c = Connection::open_with_flags(path, OpenFlags::SQLITE_OPEN_READ_ONLY | OpenFlags::SQLITE_OPEN_NO_MUTEX)?;
        sum += c.query_row("select n from t where id = 500", [], |r| r.get::<_, i64>(0))?;
    }
    report("open", t0, sum);

    // concurrent
    {
        let f = Connection::open(path)?;
        f.query_row("pragma journal_mode = wal", [], |_| Ok(()))?;
    }
    let t0 = Instant::now();
    let total: i64 = std::thread::scope(|s| {
        let hs: Vec<_> = (0..TASKS)
            .map(|_| {
                s.spawn(|| {
                    let c = Connection::open_with_flags(path, OpenFlags::SQLITE_OPEN_READ_ONLY | OpenFlags::SQLITE_OPEN_NO_MUTEX).unwrap();
                    let mut st = c.prepare_cached("select n, x, s from t where id = ?").unwrap();
                    let mut sum = 0i64;
                    for i in 0..PER_TASK {
                        sum += st
                            .query_row([(i * 7919) % ROWS + 1], |r| {
                                let n: i64 = r.get(0)?;
                                let s: String = r.get(2)?;
                                Ok(n + s.len() as i64)
                            })
                            .unwrap();
                    }
                    sum
                })
            })
            .collect();
        hs.into_iter().map(|h| h.join().unwrap()).sum()
    });
    report("concurrent", t0, total);
    let _ = std::fs::remove_file(path);
    let _ = std::fs::remove_file(format!("{}-wal", path));
    let _ = std::fs::remove_file(format!("{}-shm", path));
    Ok(())
}
