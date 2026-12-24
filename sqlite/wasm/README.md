# SQLite for WebAssembly

`sqlite3.o` is what the package links into a program built with `suraes build --target wasm32-wasi`
(see "In a browser" in [../README.md](../README.md)). It is one relocatable WebAssembly object (the format
`clang -c` and `wasm-ld -r` write, not a runnable module) of three parts:

| file | what |
|---|---|
| `src/sqlite3.c` | the SQLite 3.55.0 amalgamation (public domain; downloaded by `build.sh`, not kept here) |
| `vfs.c` | SQLite's file system for a program with one thread and files that last: `open`, `read`, `write`, `lseek`, `ftruncate`, `fsync`, `unlink` and `access` of the suraes runtime, and locks kept in the process |
| `libc.c` | the few string functions SQLite calls that the suraes runtime does not have (`strcmp`, `strchr`, `memchr`...) |

`malloc`, `free`, `memcpy`, `memset`, `memcmp`, `strlen`, the file calls and the clock are the suraes
runtime's (runtime/wasi.sur); the compiler resolves them when it links the object (compiler/wasm.sur,
"linked objects").

## Build

```sh
sh wasm/build.sh /path/to/wasi-sdk        # wasi-sdk 35 (clang and wasm-ld); needs curl, unzip, shasum
```

It downloads `sqlite-amalgamation-3550000.zip` from sqlite.org, checks its SHA-256
(`c3408626…d782`; SQLite's page lists SHA3-256 `d1ae05ff…4214`), compiles the three files with
`-Oz -mcpu=mvp -mbulk-memory` and joins them with `wasm-ld -r`. The options turn off what a page cannot
use: `SQLITE_OS_OTHER` (the VFS above is the only one), `SQLITE_THREADSAFE=0`, `SQLITE_OMIT_LOAD_EXTENSION`,
`SQLITE_OMIT_WAL`, `SQLITE_OMIT_SHARED_CACHE`, `SQLITE_OMIT_LOCALTIME`, `SQLITE_TEMP_STORE=3` (temporary
tables and sorts stay in memory), `SQLITE_DEFAULT_MEMSTATUS=0`, `SQLITE_DQS=0`; the rest of SQLite (JSON,
`RETURNING`, window functions, `ALTER TABLE`...) is in. FTS5, R-Tree and the math functions are not
(add `-DSQLITE_ENABLE_FTS5` and so on in `build.sh` and build again).

The file in the package was built on 24 December 2026 with wasi-sdk 35.0 (clang 23). (Whether a second
build gives the same bytes was not compared.)

## Sizes (3.55.0, 24 December 2026)

| | bytes |
|---|---|
| `sqlite3.o` (with the symbol and relocation tables the linker reads) | 939,006 |
| added to a program's `.wasm` (code and data, after linking) | about 730,000 |
| the object, gzip -9 | about 410,000 (a small program with it: 1,247,230 raw, 466,946 gzip) |

## Why a file in the package

A package that is built when it is installed would need clang, wasm-ld and a SQLite source on every
machine that builds an app for the web: a C toolchain for a language that wants none. A prebuilt object
is what SQLite's own WebAssembly build is (a file the page loads), and a reader can rebuild it from the pinned source with `sh build.sh`. The size of the object is the cost
to the repository (about 0.9 MB for each time it changes: when SQLite changes).
