"""The workloads of ../RESULTS.md with Python's sqlite3. One process runs them all and
prints "name ms checksum"."""
import os
import sqlite3
import sys
import threading
import time
from dataclasses import dataclass

ROWS, POINTS, INSERTS, OPENS, TASKS, PER_TASK = 1000000, 100000, 100000, 2000, 8, 25000
FILL = ("with recursive c(i) as (select 1 union all select i+1 from c where i < 1000000) "
        "insert into t select i, (i*7)%1000, i*0.5, 'row-'||i from c")
SCHEMA = "(id integer primary key, n integer not null, x real not null, s text not null)"
PATH = "/tmp/sqlite-bench-python.db"


@dataclass
class Rec:
    id: int
    n: int
    x: float
    s: str


def report(name, t0, check):
    print(f"{name} {(time.perf_counter() - t0) * 1000:.1f} {check}")


def main():
    print(f"# sqlite {sqlite3.sqlite_version} via sqlite3 (Python {sys.version.split()[0]})")
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute(f"create table t {SCHEMA}")
    db.execute(FILL)

    # point-sql: by SQL each time (the module keeps a cache of statements; it has no other way)
    t0 = time.perf_counter()
    s = 0
    sql = "select n, x, s from t where id = ?"
    for i in range(POINTS):
        n, x, t = db.execute(sql, ((i * 7919) % ROWS + 1,)).fetchone()
        s += n + int(x) + len(t.encode())
    report("point-sql", t0, s)

    # insert-sql: by SQL each time, as point-sql
    db.execute(f"create table u {SCHEMA}")
    t0 = time.perf_counter()
    db.execute("begin")
    sql = "insert into u (id, n, x, s) values (?, ?, ?, ?)"
    for i in range(INSERTS):
        db.execute(sql, (i + 1, i % 1000, i * 0.5, f"row-{i}"))
    db.execute("commit")
    report("insert-sql", t0, INSERTS)

    # batch
    db.execute(f"create table w {SCHEMA}")
    t0 = time.perf_counter()
    db.execute("begin")
    db.executemany("insert into w (id, n, x, s) values (?, ?, ?, ?)",
                   ((i + 1, i % 1000, i * 0.5, f"row-{i}") for i in range(INSERTS)))
    db.execute("commit")
    report("batch", t0, INSERTS)

    # scan
    t0 = time.perf_counter()
    s = 0
    for id_, n, x, t in db.execute("select id, n, x, s from t"):
        s += id_ + n + int(x) + len(t.encode())
    report("scan", t0, s)

    # structs
    t0 = time.perf_counter()
    db.row_factory = sqlite3.Row
    recs = [Rec(r["id"], r["n"], r["x"], r["s"]) for r in db.execute("select id, n, x, s from t")]
    s = 0
    for r in recs:
        s += r.id + r.n + int(r.x) + len(r.s.encode())
    recs = None
    db.row_factory = None
    report("structs", t0, s)

    # aggregate
    t0 = time.perf_counter()
    s = 0
    for n, c, sx, a in db.execute("select n, count(*), sum(x), avg(id) from t group by n order by n"):
        s += n + c + int(sx)
    report("aggregate", t0, s)
    db.close()

    # open
    for f in (PATH, PATH + "-wal", PATH + "-shm"):
        try:
            os.remove(f)
        except OSError:
            pass
    f = sqlite3.connect(PATH, isolation_level=None)
    f.execute(f"create table t {SCHEMA}")
    f.execute(FILL)
    f.close()
    t0 = time.perf_counter()
    s = 0
    for _ in range(OPENS):
        c = sqlite3.connect(f"file:{PATH}?mode=ro", uri=True)
        s += c.execute("select n from t where id = 500").fetchone()[0]
        c.close()
    report("open", t0, s)

    # concurrent: a thread (and connection) for each task
    w = sqlite3.connect(PATH)
    w.execute("pragma journal_mode = wal").fetchone()
    w.close()
    totals = [0] * TASKS

    def reader(k):
        c = sqlite3.connect(f"file:{PATH}?mode=ro", uri=True)
        sql = "select n, x, s from t where id = ?"
        local = 0
        for i in range(PER_TASK):
            n, x, t = c.execute(sql, ((i * 7919) % ROWS + 1,)).fetchone()
            local += n + len(t.encode())
        c.close()
        totals[k] = local

    t0 = time.perf_counter()
    ths = [threading.Thread(target=reader, args=(k,)) for k in range(TASKS)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    report("concurrent", t0, sum(totals))
    for f in (PATH, PATH + "-wal", PATH + "-shm"):
        try:
            os.remove(f)
        except OSError:
            pass


main()
