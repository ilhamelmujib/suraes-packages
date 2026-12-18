"""The pool workloads with mysqlclient (Python): 16 threads share 8 connections kept in
a queue (mysqlclient has no pool of its own). Best of 5 runs, in milliseconds."""
import os
import queue
import time
from concurrent.futures import ThreadPoolExecutor

import MySQLdb

env = lambda k, d: os.environ.get(k) or d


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
    pool = queue.LifoQueue()
    for _ in range(8):
        pool.put(MySQLdb.connect(host=env("MYSQL_HOST", "127.0.0.1"), port=int(env("MYSQL_PORT", "3306")),
                                 user=env("MYSQL_USER", "root"), passwd=env("MYSQL_PASSWORD", ""),
                                 db=env("MYSQL_DB", "bench"), ssl_mode="DISABLED", autocommit=True))

    def point(t):
        for k in range(2000):
            i = t * 2000 + k
            c = pool.get()
            try:
                cur = c.cursor()
                cur.execute("select %s + 1 as n", (i,))
                n = cur.fetchone()[0]
            finally:
                pool.put(c)
            assert n == i + 1

    def rows(_t):
        for _ in range(200):
            c = pool.get()
            try:
                cur = c.cursor()
                cur.execute("select id, name from bench_rows where id <= 100")
                all_rows = cur.fetchall()
            finally:
                pool.put(c)
            assert len(all_rows) == 100

    best("pool-point", lambda: parallel(16, point))
    best("pool-rows", lambda: parallel(16, rows))


if __name__ == "__main__":
    main()
