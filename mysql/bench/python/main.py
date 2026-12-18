"""mysqlclient (the C extension) on the workloads of bench/README.md: one connection and
LOAD DATA LOCAL INFILE from a file the program writes."""
import os
import sys
import tempfile
import time

import MySQLdb
import MySQLdb.cursors

env = lambda k, d: os.environ.get(k) or d
only = os.environ.get("ONLY", "")


def connect(cursorclass=MySQLdb.cursors.Cursor):
    return MySQLdb.connect(
        host=env("MYSQL_HOST", "127.0.0.1"),
        port=int(env("MYSQL_PORT", "3306")),
        user=env("MYSQL_USER", "root"),
        passwd=env("MYSQL_PASSWORD", ""),
        db=env("MYSQL_DB", "bench"),
        ssl_mode="DISABLED",
        local_infile=True,
        cursorclass=cursorclass,
    )


db = connect()
cur = db.cursor()


def best(name, f):
    if only and only != name:
        return
    fastest = float("inf")
    for _ in range(5):
        t = time.perf_counter()
        f()
        fastest = min(fastest, time.perf_counter() - t)
    print(f"{name} {fastest * 1000:.1f}")
    sys.stdout.flush()


def point():
    # mysqlclient has no server-side prepared statements: the parameter is put into the
    # text of the statement by the client, and the text protocol is used
    for i in range(20000):
        cur.execute("select %s + 1 as n", (i,))
        if cur.fetchone()[0] != i + 1:
            sys.exit(2)


ROWS = "select id, name, price, ok from bench_rows"


def rows():
    # rows as they arrive: an unbuffered cursor
    c = db.cursor(MySQLdb.cursors.SSCursor)
    for _ in range(10):
        c.execute(ROWS)
        total = 0
        for r in c:
            total += r[0]
            r[1], r[2], r[3]
        if total != 5000050000:
            sys.exit(3)
    c.close()


def rows_all():
    for _ in range(10):
        cur.execute(ROWS)
        items = [(r[0], r[1], r[2], bool(r[3])) for r in cur.fetchall()]
        if sum(i[0] for i in items) != 5000050000:
            sys.exit(3)


dcur = db.cursor(MySQLdb.cursors.DictCursor)


def rows_named():
    for _ in range(10):
        dcur.execute(ROWS)
        total = 0
        for r in dcur.fetchall():
            total += r["id"]
            r["name"], r["price"], r["ok"]
        if total != 5000050000:
            sys.exit(3)


INS = "insert into bench_items values (%s, %s, %s, %s)"


def insert():
    cur.execute("truncate bench_items")
    db.begin()
    for i in range(10000):
        cur.execute(INS, (i, f"item {i}", i * 1.5, 1 if i % 2 == 0 else 0))
    db.commit()


def batch():
    # one statement after the other: executemany would join them into one multi-row INSERT,
    # which is another statement for the server to run
    cur.execute("truncate bench_items")
    db.begin()
    for b in range(10):
        for j in range(1000):
            i = b * 1000 + j
            cur.execute(INS, (i, f"item {i}", i * 1.5, 1 if i % 2 == 0 else 0))
    db.commit()


def load():
    cur.execute("truncate bench_items")
    with tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False) as f:
        for i in range(200000):
            f.write(f"{i}\titem {i}\t{i * 1.5!r}\t{1 if i % 2 == 0 else 0}\n")
        path = f.name
    try:
        cur.execute(
            f"load data local infile '{path}' into table bench_items character set binary "
            "fields terminated by '\\t' lines terminated by '\\n'"
        )
        db.commit()
    finally:
        os.unlink(path)
    if cur.rowcount != 200000:
        sys.exit(6)


best("point", point)
best("rows", rows)
best("rows-all", rows_all)
best("rows-named", rows_named)
best("insert", insert)
best("batch", batch)
best("load", load)
