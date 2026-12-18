// The floor: the raw sqlite3 API from C. The workloads are the same in every client of
// this folder (see ../RESULTS.md): one process runs them all and prints "name ms".
#include <sqlite3.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <pthread.h>
#include <unistd.h>

#define ROWS 1000000
#define POINTS 100000
#define INSERTS 100000
#define OPENS 2000
#define TASKS 8
#define PER_TASK 25000

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1000.0 + t.tv_nsec / 1e6;
}

static void check(int rc, sqlite3 *db) {
    if (rc != SQLITE_OK && rc != SQLITE_ROW && rc != SQLITE_DONE) {
        fprintf(stderr, "sqlite error %d: %s\n", rc, sqlite3_errmsg(db));
        exit(1);
    }
}

static void exec(sqlite3 *db, const char *sql) { check(sqlite3_exec(db, sql, 0, 0, 0), db); }

static const char *FILL =
    "with recursive c(i) as (select 1 union all select i+1 from c where i < 1000000) "
    "insert into t select i, (i*7)%1000, i*0.5, 'row-'||i from c";

typedef struct { const char *path; long sum; } Task;

static void *reader(void *arg) {
    Task *t = arg;
    sqlite3 *db;
    // opened for writing but made to only read, as the pool of the suraes package does: a
    // read-only connection cannot create the WAL's shared memory file, which the system's
    // libsqlite3 on macOS needs when no connection is open
    sqlite3_open_v2(t->path, &db, SQLITE_OPEN_READWRITE | SQLITE_OPEN_NOMUTEX, 0);
    sqlite3_busy_timeout(db, 5000);
    sqlite3_exec(db, "pragma query_only = on", 0, 0, 0);
    // SQLITE_BENCH_MMAP=<bytes>: map the file, as the pool of the suraes package does by default
    const char *mm = getenv("SQLITE_BENCH_MMAP");
    if (mm) {
        char sql[64];
        snprintf(sql, sizeof sql, "pragma mmap_size = %s", mm);
        sqlite3_exec(db, sql, 0, 0, 0);
    }
    sqlite3_stmt *st;
    sqlite3_prepare_v2(db, "select n, x, s from t where id = ?", -1, &st, 0);
    long sum = 0;
    for (int i = 0; i < PER_TASK; i++) {
        sqlite3_bind_int64(st, 1, (i * 7919L) % ROWS + 1);
        if (sqlite3_step(st) == SQLITE_ROW) sum += sqlite3_column_int64(st, 0) + sqlite3_column_bytes(st, 2);
        sqlite3_reset(st);
    }
    sqlite3_finalize(st);
    sqlite3_close(db);
    t->sum = sum;
    return 0;
}

int main(void) {
    printf("# sqlite %s\n", sqlite3_libversion());
    sqlite3 *db;
    sqlite3_open_v2(":memory:", &db, SQLITE_OPEN_READWRITE | SQLITE_OPEN_NOMUTEX, 0);
    exec(db, "create table t (id integer primary key, n integer not null, x real not null, s text not null)");
    exec(db, FILL);

    double t0;
    sqlite3_stmt *st;
    long sum;

    // point: 100,000 prepared lookups by primary key
    t0 = now();
    sqlite3_prepare_v2(db, "select n, x, s from t where id = ?", -1, &st, 0);
    sum = 0;
    for (int i = 0; i < POINTS; i++) {
        sqlite3_bind_int64(st, 1, (i * 7919L) % ROWS + 1);
        if (sqlite3_step(st) == SQLITE_ROW)
            sum += sqlite3_column_int64(st, 0) + (long)sqlite3_column_double(st, 1) + sqlite3_column_bytes(st, 2);
        sqlite3_reset(st);
    }
    sqlite3_finalize(st);
    printf("point %.1f %ld\n", now() - t0, sum);

    // insert: 100,000 rows, one statement, one transaction
    exec(db, "create table u (id integer primary key, n integer not null, x real not null, s text not null)");
    t0 = now();
    exec(db, "begin");
    sqlite3_prepare_v2(db, "insert into u (id, n, x, s) values (?, ?, ?, ?)", -1, &st, 0);
    char buf[32];
    for (int i = 0; i < INSERTS; i++) {
        sqlite3_bind_int64(st, 1, i + 1);
        sqlite3_bind_int64(st, 2, i % 1000);
        sqlite3_bind_double(st, 3, i * 0.5);
        int n = snprintf(buf, sizeof buf, "row-%d", i);
        sqlite3_bind_text(st, 4, buf, n, SQLITE_TRANSIENT);
        sqlite3_step(st);
        sqlite3_reset(st);
    }
    sqlite3_finalize(st);
    exec(db, "commit");
    printf("insert %.1f %d\n", now() - t0, INSERTS);

    // scan: 1,000,000 rows, every column read
    t0 = now();
    sqlite3_prepare_v2(db, "select id, n, x, s from t", -1, &st, 0);
    sum = 0;
    while (sqlite3_step(st) == SQLITE_ROW)
        sum += sqlite3_column_int64(st, 0) + sqlite3_column_int64(st, 1) + (long)sqlite3_column_double(st, 2) + sqlite3_column_bytes(st, 3);
    sqlite3_finalize(st);
    printf("scan %.1f %ld\n", now() - t0, sum);

    // structs: the same rows into structs, columns found by name
    t0 = now();
    sqlite3_prepare_v2(db, "select id, n, x, s from t", -1, &st, 0);
    int ncols = sqlite3_column_count(st);
    sum = 0;
    int idx_id = -1, idx_n = -1, idx_x = -1, idx_s = -1;
    for (int i = 0; i < ncols; i++) {
        const char *nm = sqlite3_column_name(st, i);
        if (!strcmp(nm, "id")) idx_id = i; else if (!strcmp(nm, "n")) idx_n = i;
        else if (!strcmp(nm, "x")) idx_x = i; else if (!strcmp(nm, "s")) idx_s = i;
    }
    typedef struct { long id, n; double x; char *s; } Rec;
    Rec *recs = malloc(sizeof(Rec) * ROWS);
    int count = 0;
    while (sqlite3_step(st) == SQLITE_ROW) {
        Rec *r = &recs[count++];
        r->id = sqlite3_column_int64(st, idx_id);
        r->n = sqlite3_column_int64(st, idx_n);
        r->x = sqlite3_column_double(st, idx_x);
        r->s = strdup((const char *)sqlite3_column_text(st, idx_s));
    }
    sqlite3_finalize(st);
    for (int i = 0; i < count; i++) { sum += recs[i].id + recs[i].n + (long)recs[i].x + (long)strlen(recs[i].s); free(recs[i].s); }
    free(recs);
    printf("structs %.1f %ld\n", now() - t0, sum);

    // aggregate: group by over 1,000,000 rows
    t0 = now();
    sqlite3_prepare_v2(db, "select n, count(*), sum(x), avg(id) from t group by n order by n", -1, &st, 0);
    sum = 0;
    while (sqlite3_step(st) == SQLITE_ROW)
        sum += sqlite3_column_int64(st, 0) + sqlite3_column_int64(st, 1) + (long)sqlite3_column_double(st, 2);
    sqlite3_finalize(st);
    printf("aggregate %.1f %ld\n", now() - t0, sum);

    // open: 2,000 times open a file, read one row, close
    char path[] = "/tmp/sqlite-bench-XXXXXX";
    int fd = mkstemp(path);
    close(fd);
    {
        sqlite3 *f;
        sqlite3_open(path, &f);
        exec(f, "create table t (id integer primary key, n integer not null, x real not null, s text not null)");
        exec(f, FILL);
        sqlite3_close(f);
    }
    t0 = now();
    sum = 0;
    for (int i = 0; i < OPENS; i++) {
        sqlite3 *f;
        sqlite3_open_v2(path, &f, SQLITE_OPEN_READONLY | SQLITE_OPEN_NOMUTEX, 0);
        sqlite3_prepare_v2(f, "select n from t where id = 500", -1, &st, 0);
        if (sqlite3_step(st) == SQLITE_ROW) sum += sqlite3_column_int64(st, 0);
        sqlite3_finalize(st);
        sqlite3_close(f);
    }
    printf("open %.1f %ld\n", now() - t0, sum);

    // concurrent: 8 workers with a connection each, 25,000 lookups each (WAL file)
    {
        sqlite3 *f;
        sqlite3_open(path, &f);
        exec(f, "pragma journal_mode = wal");
        sqlite3_close(f);
    }
    t0 = now();
    pthread_t th[TASKS];
    Task tasks[TASKS];
    for (int i = 0; i < TASKS; i++) { tasks[i].path = path; pthread_create(&th[i], 0, reader, &tasks[i]); }
    sum = 0;
    for (int i = 0; i < TASKS; i++) { pthread_join(th[i], 0); sum += tasks[i].sum; }
    printf("concurrent %.1f %ld\n", now() - t0, sum);

    sqlite3_close(db);
    unlink(path);
    char wal[64];
    snprintf(wal, sizeof wal, "%s-wal", path); unlink(wal);
    snprintf(wal, sizeof wal, "%s-shm", path); unlink(wal);
    return 0;
}
