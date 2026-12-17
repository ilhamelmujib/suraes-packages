// hiredis on the workloads of bench/README.md: replies read as hiredis gives them
// (redisReply trees); values copied out as the others do.
#include <hiredis/hiredis.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec / 1e9; }
static redisContext *db;
static char *keys[1000];
static size_t klen[1000];

static void check(redisReply *r) { if (!r || r->type == REDIS_REPLY_ERROR) { fprintf(stderr, "error\n"); exit(1); } }

static void w_set(void) { char k[16]; for (int i = 0; i < 20000; i++) { snprintf(k, 16, "k%d", i % 100); redisReply *r = redisCommand(db, "SET %s %s", k, "0123456789abcdef"); check(r); freeReplyObject(r); } }
static void w_get(void) { char k[16]; for (int i = 0; i < 20000; i++) { snprintf(k, 16, "k%d", i % 100); redisReply *r = redisCommand(db, "GET %s", k); check(r); char *v = strndup(r->str, r->len); free(v); freeReplyObject(r); } }
static void w_mget(void) {
  const char *argv[1001]; size_t lens[1001]; argv[0] = "MGET"; lens[0] = 4;
  for (int i = 0; i < 1000; i++) { argv[i + 1] = keys[i]; lens[i + 1] = klen[i]; }
  for (int n = 0; n < 200; n++) { redisReply *r = redisCommandArgv(db, 1001, argv, lens); check(r);
    for (size_t i = 0; i < r->elements; i++) { char *v = strndup(r->element[i]->str, r->element[i]->len); free(v); } freeReplyObject(r); }
}
static void w_pipeline(void) { for (int n = 0; n < 10; n++) { for (int i = 0; i < 10000; i++) redisAppendCommand(db, "INCR counter");
  for (int i = 0; i < 10000; i++) { redisReply *r; redisGetReply(db, (void **)&r); check(r); freeReplyObject(r); } } }
static void w_big(void) { for (int n = 0; n < 200; n++) { redisReply *r = redisCommand(db, "GET big"); check(r); if (r->len != 1048576) exit(1); char *v = malloc(r->len); memcpy(v, r->str, r->len); free(v); freeReplyObject(r); } }
static void w_hgetall(void) { for (int n = 0; n < 2000; n++) { redisReply *r = redisCommand(db, "HGETALL h"); check(r); if (r->elements != 200) exit(1);
  for (size_t i = 0; i < r->elements; i++) { char *v = strndup(r->element[i]->str, r->element[i]->len); free(v); } freeReplyObject(r); } }
static void w_lrange(void) { for (int n = 0; n < 1000; n++) { redisReply *r = redisCommand(db, "LRANGE l 0 -1"); check(r); if (r->elements != 1000) exit(1);
  for (size_t i = 0; i < r->elements; i++) { char *v = strndup(r->element[i]->str, r->element[i]->len); free(v); } freeReplyObject(r); } }

static void best(const char *name, void (*f)(void)) { double b = 1e9; for (int r = 0; r < 5; r++) { double t = now(); f(); double d = now() - t; if (d < b) b = d; } printf("%s %.1f\n", name, b * 1000); fflush(stdout); }

int main(void) {
  const char *addr = getenv("REDIS_ADDR"); if (!addr) addr = "127.0.0.1:6379";
  char host[256]; strncpy(host, addr, 255); char *colon = strrchr(host, ':'); *colon = 0; int port = atoi(colon + 1);
  db = redisConnect(host, port); if (!db || db->err) { fprintf(stderr, "connect\n"); return 1; }
  freeReplyObject(redisCommand(db, "FLUSHDB"));
  for (int i = 0; i < 1000; i++) { keys[i] = malloc(16); klen[i] = snprintf(keys[i], 16, "m%d", i);
    freeReplyObject(redisCommand(db, "SET %s %s", keys[i], "0123456789abcdef0123456789abcdef")); }
  char *bigv = malloc(1048576); memset(bigv, 'x', 1048576); freeReplyObject(redisCommand(db, "SET big %b", bigv, (size_t)1048576));
  char tmp[32];
  for (int i = 0; i < 100; i++) { snprintf(tmp, 32, "value %d", i); freeReplyObject(redisCommand(db, "HSET h f%d %s", i, tmp)); }
  for (int i = 0; i < 1000; i++) { snprintf(tmp, 32, "item %d", i); freeReplyObject(redisCommand(db, "RPUSH l %s", tmp)); }
  best("set", w_set); best("get", w_get); best("mget", w_mget); best("pipeline", w_pipeline); best("big", w_big); best("hgetall", w_hgetall); best("lrange", w_lrange);
  return 0;
}
