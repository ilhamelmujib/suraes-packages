"""The pool workloads with psycopg_pool (Python, psycopg 3's C implementation): 16
threads share 8 connections. Best of 5 runs, in milliseconds.

    pip install "psycopg[binary]" psycopg-pool
    PG_URL=postgres://user:pass@127.0.0.1:5432/db python pool.py
"""

import os
import time
from concurrent.futures import ThreadPoolExecutor

from psycopg_pool import ConnectionPool


def best(name, body):
    fastest = float("inf")
    for _ in range(5):
        t = time.perf_counter()
        body()
        fastest = min(fastest, time.perf_counter() - t)
    print(f"{name} {fastest * 1000:.1f}")


def parallel(n, body):
    with ThreadPoolExecutor(max_workers=n) as ex:
        for f in [ex.submit(body, t) for t in range(n)]:
            f.result()


def main():
    db = ConnectionPool(os.environ["PG_URL"], min_size=8, max_size=8, kwargs={"autocommit": True})
    db.wait()

    def point(t):
        for k in range(2000):
            i = t * 2000 + k
            with db.connection() as c:
                n = c.execute("select %s::int + 1 as n", (i,), prepare=True).fetchone()[0]
            assert n == i + 1

    def rows(_t):
        for _ in range(200):
            with db.connection() as c:
                all_rows = c.execute("select i as id, 'item ' || i as name from generate_series(1, 100) i",
                                     prepare=True).fetchall()
            assert len(all_rows) == 100

    best("pool-point", lambda: parallel(16, point))
    best("pool-rows", lambda: parallel(16, rows))
    db.close()


if __name__ == "__main__":
    main()
