"""The postgres package's workloads with psycopg 3 (Python, its C implementation):
best of 5 runs, in milliseconds.

    pip install "psycopg[binary]"
    PG_URL=postgres://user:pass@127.0.0.1:5432/db python main.py
"""

import os
import time

import psycopg
from psycopg.rows import dict_row

ROWS_SQL = ("select i as id, 'item ' || i as name, i * 1.5::float8 as price, i % 2 = 0 as ok "
            "from generate_series(1, 100000) i")
INSERT_SQL = "insert into bench_items values (%s, %s, %s, %s)"


def best(name, body):
    fastest = float("inf")
    for _ in range(5):
        t = time.perf_counter()
        body()
        fastest = min(fastest, time.perf_counter() - t)
    print(f"{name} {fastest * 1000:.1f}")


def main():
    db = psycopg.connect(os.environ["PG_URL"], autocommit=True)
    db.execute("drop table if exists bench_items")
    db.execute("create table bench_items (id int, name text, price float8, ok bool)")

    def point():
        cur = db.cursor()
        for i in range(20000):
            n = cur.execute("select %s::int + 1 as n", (i,), prepare=True).fetchone()[0]
            assert n == i + 1

    def rows():
        # rows as they arrive (single-row mode), by position
        for _ in range(10):
            total = 0
            for r in db.cursor().stream(ROWS_SQL):
                total += r[0]
                _ = (r[1], r[2], r[3])
            assert total == 5000050000

    def rows_all():
        for _ in range(10):
            cur = db.cursor()
            cur.execute(ROWS_SQL, prepare=True)
            total = 0
            for r in cur.fetchall():
                total += r[0]
                _ = (r[1], r[2], r[3])
            assert total == 5000050000

    def rows_named():
        for _ in range(10):
            cur = db.cursor(row_factory=dict_row)
            cur.execute(ROWS_SQL, prepare=True)
            total = 0
            for r in cur.fetchall():
                total += r["id"]
                _ = (r["name"], r["price"], r["ok"])
            assert total == 5000050000

    def insert():
        db.execute("truncate bench_items")
        cur = db.cursor()
        with db.transaction():
            for i in range(10000):
                cur.execute(INSERT_SQL, (i, f"item {i}", i * 1.5, i % 2 == 0), prepare=True)

    def pipeline():
        db.execute("truncate bench_items")
        cur = db.cursor()
        for b in range(10):
            with db.pipeline():
                for j in range(1000):
                    i = b * 1000 + j
                    cur.execute(INSERT_SQL, (i, f"item {i}", i * 1.5, i % 2 == 0), prepare=True)

    def copy():
        # the binary format
        db.execute("truncate bench_items")
        with db.cursor().copy("copy bench_items (id, name, price, ok) from stdin (format binary)") as cp:
            cp.set_types(["int4", "text", "float8", "bool"])
            for i in range(200000):
                cp.write_row((i, f"item {i}", i * 1.5, i % 2 == 0))

    best("point", point)
    best("rows", rows)
    best("rows-all", rows_all)
    best("rows-named", rows_named)
    best("insert", insert)
    best("pipeline", pipeline)
    best("copy", copy)
    db.execute("drop table bench_items")


if __name__ == "__main__":
    main()
