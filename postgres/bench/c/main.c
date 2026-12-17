// libpq (C) on the five workloads of bench/README.md: prepared statements, text
// results, the pipeline mode of libpq 14+, and COPY.
#include <libpq-fe.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

static void check(PGconn *c, PGresult *r, ExecStatusType want) {
    if (PQresultStatus(r) != want) {
        fprintf(stderr, "error: %s", PQerrorMessage(c));
        exit(1);
    }
}

static void run(PGconn *c, const char *sql) {
    PGresult *r = PQexec(c, sql);
    check(c, r, PQresultStatus(r) == PGRES_TUPLES_OK ? PGRES_TUPLES_OK : PGRES_COMMAND_OK);
    PQclear(r);
}

static PGconn *db;

static void point(void) {
    char buf[32];
    for (int i = 0; i < 20000; i++) {
        snprintf(buf, sizeof buf, "%d", i);
        const char *v[1] = {buf};
        PGresult *r = PQexecPrepared(db, "point", 1, v, NULL, NULL, 0);
        check(db, r, PGRES_TUPLES_OK);
        if (atol(PQgetvalue(r, 0, 0)) != i + 1) exit(2);
        PQclear(r);
    }
}

static void rows(void) {
    for (int k = 0; k < 10; k++) {
        PGresult *r = PQexecPrepared(db, "rows", 0, NULL, NULL, NULL, 0);
        check(db, r, PGRES_TUPLES_OK);
        long sum = 0;
        int n = PQntuples(r);
        for (int i = 0; i < n; i++) {
            sum += atol(PQgetvalue(r, i, 0));
            volatile const char *name = PQgetvalue(r, i, 1);
            volatile double price = strtod(PQgetvalue(r, i, 2), NULL);
            volatile int ok = PQgetvalue(r, i, 3)[0] == 't';
            (void)name; (void)price; (void)ok;
        }
        if (sum != 5000050000L) exit(3);
        PQclear(r);
    }
}

/* the same rows, each value found by its column's name (PQfnumber), as the
   suraes client's r.int("id") does */
static void rows_named(void) {
    for (int k = 0; k < 10; k++) {
        PGresult *r = PQexecPrepared(db, "rows", 0, NULL, NULL, NULL, 0);
        check(db, r, PGRES_TUPLES_OK);
        long sum = 0;
        int n = PQntuples(r);
        for (int i = 0; i < n; i++) {
            sum += atol(PQgetvalue(r, i, PQfnumber(r, "id")));
            volatile const char *name = PQgetvalue(r, i, PQfnumber(r, "name"));
            volatile double price = strtod(PQgetvalue(r, i, PQfnumber(r, "price")), NULL);
            volatile int ok = PQgetvalue(r, i, PQfnumber(r, "ok"))[0] == 't';
            (void)name; (void)price; (void)ok;
        }
        if (sum != 5000050000L) exit(3);
        PQclear(r);
    }
}

static void insert_one(int i, int pipelined) {
    char a[32], b[48], c[48];
    snprintf(a, sizeof a, "%d", i);
    snprintf(b, sizeof b, "item %d", i);
    snprintf(c, sizeof c, "%.17g", i * 1.5);
    const char *v[4] = {a, b, c, i % 2 == 0 ? "t" : "f"};
    if (pipelined) {
        if (!PQsendQueryPrepared(db, "ins", 4, v, NULL, NULL, 0)) exit(4);
    } else {
        PGresult *r = PQexecPrepared(db, "ins", 4, v, NULL, NULL, 0);
        check(db, r, PGRES_COMMAND_OK);
        PQclear(r);
    }
}

static void insert(void) {
    run(db, "truncate bench_items");
    run(db, "begin");
    for (int i = 0; i < 10000; i++) insert_one(i, 0);
    run(db, "commit");
}

static void pipeline(void) {
    run(db, "truncate bench_items");
    for (int b = 0; b < 10; b++) {
        PQenterPipelineMode(db);
        for (int j = 0; j < 1000; j++) insert_one(b * 1000 + j, 1);
        PQpipelineSync(db);
        for (;;) {
            PGresult *r = PQgetResult(db);
            if (r == NULL) continue;
            ExecStatusType s = PQresultStatus(r);
            PQclear(r);
            if (s == PGRES_PIPELINE_SYNC) break;
            if (s != PGRES_COMMAND_OK) { fprintf(stderr, "%s", PQerrorMessage(db)); exit(5); }
        }
        PQexitPipelineMode(db);
    }
}

static void copy(void) {
    run(db, "truncate bench_items");
    PGresult *r = PQexec(db, "copy bench_items from stdin");
    check(db, r, PGRES_COPY_IN);
    PQclear(r);
    char *buf = malloc(1 << 16);
    size_t len = 0;
    for (int i = 0; i < 200000; i++) {
        if (len > (1 << 16) - 128) {
            PQputCopyData(db, buf, (int)len);
            len = 0;
        }
        len += snprintf(buf + len, 128, "%d\titem %d\t%.17g\t%s\n", i, i, i * 1.5, i % 2 == 0 ? "t" : "f");
    }
    PQputCopyData(db, buf, (int)len);
    PQputCopyEnd(db, NULL);
    r = PQgetResult(db);
    check(db, r, PGRES_COMMAND_OK);
    if (atol(PQcmdTuples(r)) != 200000) exit(6);
    PQclear(r);
    free(buf);
}

static void best(const char *name, void (*f)(void)) {
    double fastest = 1e9;
    for (int k = 0; k < 5; k++) {
        double t = now();
        f();
        double d = now() - t;
        if (d < fastest) fastest = d;
    }
    printf("%s %.1f\n", name, fastest * 1000);
}

int main(void) {
    const char *url = getenv("PG_URL");
    db = PQconnectdb(url ? url : "postgres://postgres@127.0.0.1:5432/postgres");
    if (PQstatus(db) != CONNECTION_OK) { fprintf(stderr, "%s", PQerrorMessage(db)); return 1; }
    run(db, "drop table if exists bench_items");
    run(db, "create table bench_items (id int, name text, price float8, ok bool)");
    PQclear(PQprepare(db, "point", "select $1::int + 1 as n", 0, NULL));
    PQclear(PQprepare(db, "rows", "select i as id, 'item ' || i as name, i * 1.5::float8 as price, i % 2 = 0 as ok from generate_series(1, 100000) i", 0, NULL));
    PQclear(PQprepare(db, "ins", "insert into bench_items values ($1, $2, $3, $4)", 0, NULL));
    best("point", point);
    best("rows", rows);
    best("rows-named", rows_named);
    best("insert", insert);
    best("pipeline", pipeline);
    best("copy", copy);
    run(db, "drop table bench_items");
    PQfinish(db);
    return 0;
}
