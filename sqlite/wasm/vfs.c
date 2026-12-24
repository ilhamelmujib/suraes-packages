/* The file system of SQLite in a WebAssembly program: one VFS, written for a single process
   with a single thread that has files that last (the page's storage, see ui/web/README.md).
   It uses only the calls the suraes runtime for wasm32-wasi provides: open, close, read, write,
   lseek, ftruncate, fsync, unlink, access, clock_gettime, nanosleep, getentropy.

   Locks are kept in the process only (the table `inodes`: who holds what on each file, so that
   connections of different tasks keep out of each other's way, as they do between processes);
   the host keeps a second tab out of a database file (the package takes a lock of the page,
   `web_lock_try`, before it opens one).
   Shared memory is not provided, so write-ahead logging is not available (SQLITE_OMIT_WAL). */
#include "sqlite3.h"
#include <string.h>
#include <stddef.h>

extern int open(const char *, int, int);
extern int close(int);
extern long read(int, void *, unsigned long);
extern long write(int, const void *, unsigned long);
extern long long lseek(int, long long, int);
extern int ftruncate(int, long long);
extern int fsync(int);
extern int unlink(const char *);
extern int access(const char *, int);
extern int clock_gettime(int, void *);
extern int nanosleep(const void *, void *);
extern int getentropy(void *, unsigned long);

typedef struct Inode {
  char name[512];
  int refs;       /* open files */
  int nShared;    /* files with a SHARED lock or more */
  void *reserved; /* the file with RESERVED or more */
  void *pending;  /* the file with PENDING or more */
  void *exclusive;
} Inode;

#define MAX_INODES 32
static Inode inodes[MAX_INODES];

typedef struct SrFile {
  sqlite3_io_methods const *pMethods;
  int fd;
  int deleteOnClose;
  char *zName;
  int lock;
  Inode *inode;
} SrFile;

static Inode *inodeOf(const char *name) {
  int i, free_ = -1;
  size_t n = strlen(name);
  if (n >= sizeof(inodes[0].name)) return 0;
  for (i = 0; i < MAX_INODES; i++) {
    if (inodes[i].refs > 0) { if (strcmp(inodes[i].name, name) == 0) return &inodes[i]; }
    else if (free_ < 0) free_ = i;
  }
  if (free_ < 0) return 0;
  memset(&inodes[free_], 0, sizeof(Inode));
  memcpy(inodes[free_].name, name, n + 1);
  return &inodes[free_];
}

static int srUnlock(sqlite3_file *f, int l);

static int srClose(sqlite3_file *f) {
  SrFile *p = (SrFile *)f;
  int rc;
  srUnlock(f, SQLITE_LOCK_NONE);
  p->inode->refs--;
  rc = close(p->fd) == 0 ? SQLITE_OK : SQLITE_IOERR_CLOSE;
  if (p->deleteOnClose && p->zName) unlink(p->zName);
  return rc;
}

static int srRead(sqlite3_file *f, void *buf, int n, sqlite3_int64 off) {
  SrFile *p = (SrFile *)f;
  int got = 0;
  if (lseek(p->fd, off, 0) < 0) return SQLITE_IOERR_READ;
  while (got < n) {
    long r = read(p->fd, (char *)buf + got, (unsigned long)(n - got));
    if (r < 0) return SQLITE_IOERR_READ;
    if (r == 0) break;
    got += (int)r;
  }
  if (got == n) return SQLITE_OK;
  memset((char *)buf + got, 0, (size_t)(n - got));
  return SQLITE_IOERR_SHORT_READ;
}

static int srWrite(sqlite3_file *f, const void *buf, int n, sqlite3_int64 off) {
  SrFile *p = (SrFile *)f;
  int put = 0;
  if (lseek(p->fd, off, 0) < 0) return SQLITE_IOERR_WRITE;
  while (put < n) {
    long r = write(p->fd, (const char *)buf + put, (unsigned long)(n - put));
    if (r <= 0) return SQLITE_FULL;
    put += (int)r;
  }
  return SQLITE_OK;
}

static int srTruncate(sqlite3_file *f, sqlite3_int64 size) {
  return ftruncate(((SrFile *)f)->fd, size) == 0 ? SQLITE_OK : SQLITE_IOERR_TRUNCATE;
}

static int srSync(sqlite3_file *f, int flags) {
  (void)flags;
  return fsync(((SrFile *)f)->fd) == 0 ? SQLITE_OK : SQLITE_IOERR_FSYNC;
}

static int srFileSize(sqlite3_file *f, sqlite3_int64 *size) {
  long long n = lseek(((SrFile *)f)->fd, 0, 2);
  if (n < 0) return SQLITE_IOERR_FSTAT;
  *size = n;
  return SQLITE_OK;
}

static int srLock(sqlite3_file *f, int l) {
  SrFile *p = (SrFile *)f;
  Inode *n = p->inode;
  if (p->lock >= l) return SQLITE_OK;
  if (l == SQLITE_LOCK_SHARED) {
    if (n->pending || n->exclusive) return SQLITE_BUSY;
    n->nShared++;
  } else if (l == SQLITE_LOCK_RESERVED) {
    if (n->reserved && n->reserved != p) return SQLITE_BUSY;
    n->reserved = p;
  } else if (l == SQLITE_LOCK_PENDING) {
    n->pending = p;
  } else if (l == SQLITE_LOCK_EXCLUSIVE) {
    n->pending = p;
    if (n->nShared > 1) { p->lock = SQLITE_LOCK_PENDING; return SQLITE_BUSY; }
    n->exclusive = p;
  }
  p->lock = l;
  return SQLITE_OK;
}

static int srUnlock(sqlite3_file *f, int l) {
  SrFile *p = (SrFile *)f;
  Inode *n = p->inode;
  if (p->lock <= l) return SQLITE_OK;
  if (n->exclusive == p && l < SQLITE_LOCK_EXCLUSIVE) n->exclusive = 0;
  if (n->pending == p && l < SQLITE_LOCK_PENDING) n->pending = 0;
  if (n->reserved == p && l < SQLITE_LOCK_RESERVED) n->reserved = 0;
  if (l == SQLITE_LOCK_NONE && p->lock >= SQLITE_LOCK_SHARED) n->nShared--;
  p->lock = l;
  return SQLITE_OK;
}

static int srCheckReservedLock(sqlite3_file *f, int *out) {
  SrFile *p = (SrFile *)f;
  *out = p->inode->reserved != 0 && p->inode->reserved != p;
  return SQLITE_OK;
}
static int srFileControl(sqlite3_file *f, int op, void *arg) { (void)f; (void)op; (void)arg; return SQLITE_NOTFOUND; }
static int srSectorSize(sqlite3_file *f) { (void)f; return 4096; }
static int srDeviceCharacteristics(sqlite3_file *f) { (void)f; return 0; }

static const sqlite3_io_methods srIo = {
  1, srClose, srRead, srWrite, srTruncate, srSync, srFileSize, srLock, srUnlock, srCheckReservedLock,
  srFileControl, srSectorSize, srDeviceCharacteristics, 0, 0, 0, 0, 0, 0
};

static int srOpen(sqlite3_vfs *vfs, sqlite3_filename name, sqlite3_file *f, int flags, int *outFlags) {
  SrFile *p = (SrFile *)f;
  int oflags;
  (void)vfs;
  p->pMethods = 0;
  if (name == 0) return SQLITE_CANTOPEN; /* temporary files: SQLITE_TEMP_STORE=3 keeps them in memory */
  oflags = (flags & SQLITE_OPEN_READWRITE) ? 2 : 0;
  if (flags & SQLITE_OPEN_CREATE) oflags |= 64;
  if (flags & SQLITE_OPEN_EXCLUSIVE) oflags |= 128;
  p->inode = inodeOf(name);
  if (p->inode == 0) return SQLITE_CANTOPEN;
  p->fd = open(name, oflags, 0600);
  if (p->fd < 0) return SQLITE_CANTOPEN;
  p->inode->refs++;
  p->lock = SQLITE_LOCK_NONE;
  p->deleteOnClose = (flags & SQLITE_OPEN_DELETEONCLOSE) != 0;
  p->zName = p->deleteOnClose ? (char *)name : 0;
  if (outFlags) *outFlags = flags;
  p->pMethods = &srIo;
  return SQLITE_OK;
}

static int srDelete(sqlite3_vfs *vfs, const char *name, int syncDir) {
  (void)vfs; (void)syncDir;
  return unlink(name) == 0 ? SQLITE_OK : SQLITE_IOERR_DELETE_NOENT;
}

static int srAccess(sqlite3_vfs *vfs, const char *name, int flags, int *out) {
  (void)vfs; (void)flags;
  *out = access(name, 0) == 0;
  return SQLITE_OK;
}

static int srFullPathname(sqlite3_vfs *vfs, const char *name, int n, char *out) {
  size_t len = strlen(name);
  (void)vfs;
  if ((int)len >= n) return SQLITE_CANTOPEN;
  memcpy(out, name, len + 1);
  return SQLITE_OK;
}

static int srRandomness(sqlite3_vfs *vfs, int n, char *out) {
  int done = 0;
  (void)vfs;
  while (done < n) {
    int k = n - done > 256 ? 256 : n - done;
    if (getentropy(out + done, (unsigned long)k) != 0) break;
    done += k;
  }
  return done;
}

static int srSleep(sqlite3_vfs *vfs, int micros) {
  long long ts[2];
  (void)vfs;
  ts[0] = micros / 1000000;
  ts[1] = (long long)(micros % 1000000) * 1000;
  nanosleep(ts, 0);
  return micros;
}

static int srCurrentTimeInt64(sqlite3_vfs *vfs, sqlite3_int64 *out) {
  long long ts[2];
  (void)vfs;
  clock_gettime(0, ts);
  /* milliseconds since the Julian day 0: 2440587.5 days is 1970-01-01 */
  *out = (sqlite3_int64)(24405875LL * 8640000LL / 100LL) + ts[0] * 1000LL + ts[1] / 1000000LL;
  return SQLITE_OK;
}

static int srCurrentTime(sqlite3_vfs *vfs, double *out) {
  sqlite3_int64 ms;
  srCurrentTimeInt64(vfs, &ms);
  *out = (double)ms / 86400000.0;
  return SQLITE_OK;
}

static int srGetLastError(sqlite3_vfs *vfs, int n, char *out) { (void)vfs; (void)n; (void)out; return 0; }

static sqlite3_vfs srVfs = {
  2, sizeof(SrFile), 512, 0, "suraes", 0, srOpen, srDelete, srAccess, srFullPathname,
  0, 0, 0, 0, srRandomness, srSleep, srCurrentTime, srGetLastError, srCurrentTimeInt64, 0, 0, 0
};

int sqlite3_os_init(void) { return sqlite3_vfs_register(&srVfs, 1); }
int sqlite3_os_end(void) { return SQLITE_OK; }
