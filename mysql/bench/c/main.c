// libmysqlclient (or MariaDB Connector/C) on the workloads of bench/README.md:
// prepared statements (binary protocol) and LOAD DATA LOCAL INFILE.
#include <mysql.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec / 1e9;
}

static MYSQL *db;

static void die(const char *what) {
    fprintf(stderr, "error: %s: %s\n", what, mysql_error(db));
    exit(1);
}

static void run(const char *sql) {
    if (mysql_query(db, sql)) die(sql);
}

static MYSQL_STMT *prepare(const char *sql) {
    MYSQL_STMT *s = mysql_stmt_init(db);
    if (mysql_stmt_prepare(s, sql, strlen(sql))) {
        fprintf(stderr, "prepare: %s\n", mysql_stmt_error(s));
        exit(1);
    }
    return s;
}

static MYSQL_STMT *point_stmt, *rows_stmt, *ins_stmt;

static void point(void) {
    long long i, n;
    MYSQL_BIND p[1], r[1];
    memset(p, 0, sizeof p);
    memset(r, 0, sizeof r);
    p[0].buffer_type = MYSQL_TYPE_LONGLONG;
    p[0].buffer = &i;
    r[0].buffer_type = MYSQL_TYPE_LONGLONG;
    r[0].buffer = &n;
    mysql_stmt_bind_param(point_stmt, p);
    mysql_stmt_bind_result(point_stmt, r);
    for (i = 0; i < 20000; i++) {
        if (mysql_stmt_execute(point_stmt)) die("point execute");
        if (mysql_stmt_fetch(point_stmt)) die("point fetch");
        if (n != i + 1) exit(2);
        mysql_stmt_fetch(point_stmt);  // the end of the result
        mysql_stmt_free_result(point_stmt);
    }
}

typedef struct {
    int id;
    char name[40];
    double price;
    signed char ok;
} item;

/* rows as they come (no mysql_stmt_store_result): fetched into bound buffers */
static void rows(void) {
    int id;
    char name[64];
    unsigned long name_len;
    double price;
    signed char ok;
    MYSQL_BIND r[4];
    memset(r, 0, sizeof r);
    r[0].buffer_type = MYSQL_TYPE_LONG;
    r[0].buffer = &id;
    r[1].buffer_type = MYSQL_TYPE_STRING;
    r[1].buffer = name;
    r[1].buffer_length = sizeof name;
    r[1].length = &name_len;
    r[2].buffer_type = MYSQL_TYPE_DOUBLE;
    r[2].buffer = &price;
    r[3].buffer_type = MYSQL_TYPE_TINY;
    r[3].buffer = &ok;
    for (int k = 0; k < 10; k++) {
        if (mysql_stmt_execute(rows_stmt)) die("rows execute");
        mysql_stmt_bind_result(rows_stmt, r);
        long sum = 0;
        int rc;
        while ((rc = mysql_stmt_fetch(rows_stmt)) == 0 || rc == MYSQL_DATA_TRUNCATED) {
            sum += id;
            volatile char c = name[0];
            volatile double p = price;
            volatile int o = ok;
            (void)c; (void)p; (void)o;
        }
        if (sum != 5000050000L) exit(3);
        mysql_stmt_free_result(rows_stmt);
    }
}

/* all rows into an array of structs: the result is stored, then fetched */
static item *items;
static void rows_all(void) {
    if (!items) items = malloc(sizeof(item) * 100000);
    MYSQL_BIND r[4];
    unsigned long name_len;
    memset(r, 0, sizeof r);
    item cur;
    r[0].buffer_type = MYSQL_TYPE_LONG;
    r[0].buffer = &cur.id;
    r[1].buffer_type = MYSQL_TYPE_STRING;
    r[1].buffer = cur.name;
    r[1].buffer_length = sizeof cur.name;
    r[1].length = &name_len;
    r[2].buffer_type = MYSQL_TYPE_DOUBLE;
    r[2].buffer = &cur.price;
    r[3].buffer_type = MYSQL_TYPE_TINY;
    r[3].buffer = &cur.ok;
    for (int k = 0; k < 10; k++) {
        if (mysql_stmt_execute(rows_stmt)) die("rows execute");
        mysql_stmt_bind_result(rows_stmt, r);
        if (mysql_stmt_store_result(rows_stmt)) die("store");
        int n = 0;
        while (mysql_stmt_fetch(rows_stmt) == 0) items[n++] = cur;
        long sum = 0;
        for (int i = 0; i < n; i++) sum += items[i].id;
        if (n != 100000 || sum != 5000050000L) exit(3);
        mysql_stmt_free_result(rows_stmt);
    }
}

/* each value found by its column's name in the result's metadata, as the suraes
   client's r.int("id") does */
static int column(MYSQL_FIELD *f, int n, const char *name) {
    for (int i = 0; i < n; i++)
        if (strcmp(f[i].name, name) == 0) return i;
    exit(4);
}

static void rows_named(void) {
    int vals[4] = {0};
    char name[64];
    unsigned long name_len;
    double price;
    signed char ok;
    MYSQL_BIND r[4];
    memset(r, 0, sizeof r);
    r[0].buffer_type = MYSQL_TYPE_LONG;
    r[0].buffer = &vals[0];
    r[1].buffer_type = MYSQL_TYPE_STRING;
    r[1].buffer = name;
    r[1].buffer_length = sizeof name;
    r[1].length = &name_len;
    r[2].buffer_type = MYSQL_TYPE_DOUBLE;
    r[2].buffer = &price;
    r[3].buffer_type = MYSQL_TYPE_TINY;
    r[3].buffer = &ok;
    MYSQL_RES *meta = mysql_stmt_result_metadata(rows_stmt);
    MYSQL_FIELD *fields = mysql_fetch_fields(meta);
    int nf = mysql_num_fields(meta);
    for (int k = 0; k < 10; k++) {
        if (mysql_stmt_execute(rows_stmt)) die("rows execute");
        mysql_stmt_bind_result(rows_stmt, r);
        long sum = 0;
        while (mysql_stmt_fetch(rows_stmt) == 0) {
            sum += *(int *)r[column(fields, nf, "id")].buffer;
            volatile char c = ((char *)r[column(fields, nf, "name")].buffer)[0];
            volatile double p = *(double *)r[column(fields, nf, "price")].buffer;
            volatile int o = *(signed char *)r[column(fields, nf, "ok")].buffer;
            (void)c; (void)p; (void)o;
        }
        if (sum != 5000050000L) exit(3);
        mysql_stmt_free_result(rows_stmt);
    }
    mysql_free_result(meta);
}

static void insert_one(int i) {
    int id = i;
    char name[40];
    unsigned long name_len = snprintf(name, sizeof name, "item %d", i);
    double price = i * 1.5;
    signed char ok = i % 2 == 0;
    MYSQL_BIND p[4];
    memset(p, 0, sizeof p);
    p[0].buffer_type = MYSQL_TYPE_LONG;
    p[0].buffer = &id;
    p[1].buffer_type = MYSQL_TYPE_STRING;
    p[1].buffer = name;
    p[1].buffer_length = name_len;
    p[2].buffer_type = MYSQL_TYPE_DOUBLE;
    p[2].buffer = &price;
    p[3].buffer_type = MYSQL_TYPE_TINY;
    p[3].buffer = &ok;
    mysql_stmt_bind_param(ins_stmt, p);
    if (mysql_stmt_execute(ins_stmt)) die("insert");
}

static void insert(void) {
    run("truncate bench_items");
    run("start transaction");
    for (int i = 0; i < 10000; i++) insert_one(i);
    run("commit");
}

/* libmysqlclient cannot pipeline: the same statements, one round trip each */
static void batch(void) {
    run("truncate bench_items");
    run("start transaction");
    for (int b = 0; b < 10; b++)
        for (int j = 0; j < 1000; j++) insert_one(b * 1000 + j);
    run("commit");
}

/* LOAD DATA LOCAL INFILE, the rows made as the server asks for them */
typedef struct { int next; char buf[1 << 16]; } feed;

static int li_init(void **ptr, const char *filename, void *userdata) {
    feed *f = malloc(sizeof(feed));
    f->next = 0;
    *ptr = f;
    return 0;
}
static int li_read(void *ptr, char *buf, unsigned int len) {
    feed *f = ptr;
    unsigned int n = 0;
    while (f->next < 200000 && n + 128 <= len) {
        int i = f->next++;
        n += snprintf(buf + n, 128, "%d\titem %d\t%.17g\t%d\n", i, i, i * 1.5, i % 2 == 0);
    }
    return n;
}
static void li_end(void *ptr) { free(ptr); }
static int li_error(void *ptr, char *msg, unsigned int len) { snprintf(msg, len, "load failed"); return 1; }

static void load(void) {
    run("truncate bench_items");
    mysql_set_local_infile_handler(db, li_init, li_read, li_end, li_error, NULL);
    run("load data local infile 'rows' into table bench_items character set binary "
        "fields terminated by '\\t' lines terminated by '\\n'");
    if (mysql_affected_rows(db) != 200000) exit(6);
}

static void best(const char *name, void (*f)(void)) {
    const char *only = getenv("ONLY");
    if (only && *only && strcmp(only, name)) return;
    double fastest = 1e9;
    for (int k = 0; k < 5; k++) {
        double t = now();
        f();
        double d = now() - t;
        if (d < fastest) fastest = d;
    }
    printf("%s %.1f\n", name, fastest * 1000);
    fflush(stdout);
}

static const char *env(const char *k, const char *d) {
    const char *v = getenv(k);
    return v && *v ? v : d;
}

int main(void) {
    db = mysql_init(NULL);
    unsigned int one = 1;
    mysql_options(db, MYSQL_OPT_LOCAL_INFILE, &one);
#ifdef MARIADB_BASE_VERSION
#else
    unsigned int mode = SSL_MODE_DISABLED;
    mysql_options(db, MYSQL_OPT_SSL_MODE, &mode);
#endif
    if (!mysql_real_connect(db, env("MYSQL_HOST", "127.0.0.1"), env("MYSQL_USER", "root"), env("MYSQL_PASSWORD", ""),
            env("MYSQL_DB", "bench"), atoi(env("MYSQL_PORT", "3306")), NULL, 0)) {
        fprintf(stderr, "connect: %s\n", mysql_error(db));
        return 1;
    }
    point_stmt = prepare("select ? + 1 as n");
    rows_stmt = prepare("select id, name, price, ok from bench_rows");
    ins_stmt = prepare("insert into bench_items values (?, ?, ?, ?)");
    best("point", point);
    best("rows", rows);
    best("rows-all", rows_all);
    best("rows-named", rows_named);
    best("insert", insert);
    best("batch", batch);
    best("load", load);
    mysql_close(db);
    return 0;
}
