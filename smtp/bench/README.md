# Benchmarks

The same workloads in suraes (this package), and in the clients most used elsewhere:
**go-mail** (`wneessen/go-mail`) and **net/smtp** (Go), **lettre** (Rust, the blocking
transport and the tokio one), **nodemailer** (Node) and **smtplib** with the `email`
package (Python), all sending to the same sink: [sink/](sink/) is a small SMTP server in
Go that reads each message as fast as the socket gives it and throws it away, so that the
server is never the slowest part. It offers `PIPELINING`, `8BITMIME`, `SIZE` and
`ENHANCEDSTATUSCODES` (not `CHUNKING`: only suraes would use it; `-chunking` turns it on),
no TLS and no login.

Each program prints one line per workload: its name and the best of `ROUNDS` (3) runs, in
milliseconds. `run.sh` runs each workload in a process of its own, `RUNS` (3) times, and
takes the process's CPU time and peak memory from `time(1)`; `report.py` makes the tables.
[RESULTS.md](RESULTS.md) has the latest.

| Workload | What it does |
|---|---|
| startup | connect, send one message, quit: the time in the program, and the whole process (20 in a row, the shell's cost taken off) |
| seq_small_5000 | 5,000 messages over one connection, one after the other: headers with a name, a subject, a text body of 1 KB; each is built and sent |
| seq_rich_2000 | 2,000 over one connection of a message with 3 recipients, a text and an HTML body, a subject and text that are not ASCII, and an attachment of 10 KB |
| pool_small_c16_20000 | 20,000 small messages from 16 workers (goroutines, tasks, threads, promises) over a pool of 8 connections |
| large_10mb | one message with an attachment of 10 MB, built and sent on a new connection |
| build_small_100k | 100,000 small messages turned into bytes, no network |
| build_rich_20k | 20,000 of the rich message turned into bytes, no network |

The clients are used as they are meant to be: each has the message API it comes with
(`net/smtp` has none: its messages are written by hand, so it is left out of the rows
that build messages and of `seq_rich` and `large`); the pool is the one the library has
(lettre's `PoolConfig`, nodemailer's `pool: true`), or a channel of connections (go-mail,
net/smtp, smtplib have none); every client says `EHLO localhost`. suraes uses an
`Encoder` for the build rows, which is what a `Client` does with the messages it sends
(random bytes for the ids are taken from the system once for many messages).

CPU per message is the process's CPU time (user + system) minus that of a process that only
sent one message, divided by the messages sent in all the rounds.

## Running

```sh
(cd suraes && suraes build)                                  # build/smtpbench
(cd go && go build -o ../build/smtpbench-go .)               # go-mail and net/smtp
(cd rust && cargo build --release)                           # lettre
(cd node && npm install)                                     # nodemailer
(cd sink && go build -o ../build/sink .) && build/sink &     # the sink, 127.0.0.1:12525 (SINK=host:port)
sh run.sh                    # RUNS=3 ROUNDS=3, SKIP_BUILD=1; writes results.txt and starts its own sink
python3 report.py results.txt
```

`run.sh` takes `BENCH_LOCK` (a directory made with `mkdir`; it waits while it exists) so that
benchmarks on one machine do not disturb each other.
