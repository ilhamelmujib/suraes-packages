# Results

Measured on a MacBook Air (Apple silicon, 10 cores), macOS, with a loopback connection to the
sink of [sink/](sink/) (Go 1.27, no TLS, no login; it offers `PIPELINING`, `8BITMIME`, `SIZE`
and `ENHANCEDSTATUSCODES`, not `CHUNKING`). The clients: suraes 0.4-dev with this package 0.1.0,
Go 1.27 with `go-mail` v0.8.2 and the standard library's `net/smtp`, Rust 1.98 with `lettre`
0.11 (release build, LTO; the blocking transport and the tokio one), Node 24 with `nodemailer` 7
and Python 3.15 with `smtplib` and the `email` package. Every program was run 3 times for each
workload (a process of its own each time; best of 3 rounds inside); the tables have the median.
The programs were not run in the same hour (the suraes rows are from a later run than the
others, with the same sink and the same machine); every run held the machine's benchmark lock,
so no other benchmark ran at the same time. Read a difference of less than 5% as a tie.

The workloads are described in [README.md](README.md). `net/smtp` has no message builder
(its messages are written by hand), so it has no row where a message is built from fields.

#### Messages per second (higher is better; median of the runs, each the best of 3 rounds)

| workload | suraes | go-mail | net/smtp | lettre (sync) | lettre (tokio) | nodemailer | smtplib |
|---|---:|---:|---:|---:|---:|---:|---:|
| seq_small_5000 | **31618** | 8165 | 14908 | 12488 | 7917 | 6728 | 2000 |
| seq_rich_2000 | **14276** | 4645 | — | 7077 | 5972 | 1893 | 718 |
| pool_small_c16_20000 | **62783** | 15566 | 27159 | 31336 | 30734 | 11200 | 2843 |
| build_small_100k | **298160** | 181445 | — | 289360 | — | 11905 | 4780 |
| build_rich_20k | 50326 | 41746 | — | **75798** | — | 2499 | 1108 |

#### Times (milliseconds, lower is better)

| workload | suraes | go-mail | net/smtp | lettre (sync) | lettre (tokio) | nodemailer | smtplib |
|---|---:|---:|---:|---:|---:|---:|---:|
| large_10mb (ms) | **14.6** | 51.3 | — | 19.9 | 20.3 | 37.8 | 199.3 |
| startup, first message sent, in the program (ms) | 0.47 | 0.56 | 0.41 | 0.49 | **0.36** | 6.88 | 3.42 |
| startup, the whole process (ms) | **2** | 4 | 4 | 2 | **2** | 39 | 32 |

#### CPU per message (microseconds of user + system time, startup subtracted; lower is better)

| workload | suraes | go-mail | net/smtp | lettre (sync) | lettre (tokio) | nodemailer | smtplib |
|---|---:|---:|---:|---:|---:|---:|---:|
| seq_small_5000 | 32.6 | 58.5 | **29.2** | 31.3 | 77.9 | 141.6 | 324.6 |
| seq_rich_2000 | 69.8 | 161.2 | — | **66.5** | 103.2 | 385.7 | 1121.7 |
| pool_small_c16_20000 | **54.1** | 197.6 | 108.1 | 94.5 | 91.5 | 102.9 | 509.3 |
| build_small_100k | **3.4** | 6.2 | — | 3.5 | — | 52.8 | 212.5 |
| build_rich_20k | 20.1 | 39.5 | — | **13.2** | — | 201.4 | 925.5 |
| large_10mb (ms of CPU per message) | **13.0** | 65.7 | — | 16.3 | 16.3 | 44.7 | 196.7 |

#### Peak memory (MB, lower is better)

| workload | suraes | go-mail | net/smtp | lettre (sync) | lettre (tokio) | nodemailer | smtplib |
|---|---:|---:|---:|---:|---:|---:|---:|
| seq_small_5000 | **2** | 18 | 17 | 2 | 3 | 208 | 25 |
| pool_small_c16_20000 | 8 | 20 | 19 | **3** | 3 | 212 | 28 |
| large_10mb | **25** | 163 | — | 60 | 61 | 196 | 161 |
| build_rich_20k | **2** | 19 | — | 2 | — | 211 | 26 |

#### suraes against the best of the others

| workload | suraes | best other | ratio |
|---|---:|---|---:|
| seq_small_5000 | 31618 msg/s | net/smtp 14908 msg/s | 2.12× faster |
| seq_rich_2000 | 14276 msg/s | lettre (sync) 7077 msg/s | 2.02× faster |
| pool_small_c16_20000 | 62783 msg/s | lettre (sync) 31336 msg/s | 2.00× faster |
| build_small_100k | 298160 msg/s | lettre (sync) 289360 msg/s | 1.03× faster |
| build_rich_20k | 50326 msg/s | lettre (sync) 75798 msg/s | 0.66× SLOWER |
| large_10mb | 14.62 ms | lettre (sync) 19.89 ms | 1.36× faster |
| startup | 0.47 ms | lettre (tokio) 0.36 ms | 0.77× SLOWER |

## Where suraes loses, and why

- **build_rich** (a message with 2 bodies, 3 recipients, non-ASCII text and a 10 KB attachment turned into
  bytes): 19.9 µs against lettre's 13.2 µs. A profile of the loop puts 60% of the time in the base64
  of the attachment, which is a loop that appends four bytes to a list for each three it reads
  (about 0.9 ns per byte); the rest is the headers, the quoted-printable bodies and the
  parsing of five addresses. `std.net` and the lists have no call that writes several bytes at once,
  and the only way to do it faster is to write through raw pointers into the lists' memory (`std.unsafe`), which a package should not do. The same loop is what makes `seq_rich` close to
  the best in CPU (69.8 µs against 66.5 µs for lettre), though suraes sends 2 times more messages
  a second there.
- **startup**: 0.47 ms from the start of `main` to the first message accepted, against 0.36 ms for lettre
  on tokio and 0.41 ms for net/smtp. 0.25 ms of it is `net.connect` itself (the same call in a
  program that does nothing else), which Go and Rust do faster.
- **CPU of one connection** (`seq_small`: 32.6 µs against 29.2 µs for net/smtp, which sends half as many
  messages a second): the client reads a reply by asking the socket in a loop for up to 200 µs
  before it sleeps, because the reply of a server on this computer comes within 20 µs and a sleep and
  a wake-up take longer than that. Half of the process's time is those reads (an `xctrace`
  profile: `recvfrom` 54%). A pool does not spin, and its CPU is the lowest in the table.
- **memory of a pool**: 8 MB against 3 MB for lettre: 8 connections with their buffers, and
  16 tasks with their stacks.

## What was done to get here

Profiles with `xctrace` (Time Profiler) of the build loops showed, in order: `getentropy` for the random
part of every `Message-ID` (a message asked the system three times; now an `Encoder` takes 4 KB at a time),
`out += bytes` on a list passed as `inout`, which copies element by element (60 times slower than
`out.addAll(bytes)`; every append in the package is `addAll`), the date written with `{x:02}`
formatting (now made once for each second), the scan of 13 MB of base64 for a line that starts
with a dot (an encoded message says whether it needs the dots doubled: base64 never does), and
a buffer that grew in steps (it is sized for the message first). Sending is a single flight for
a message with one recipient: with `PIPELINING` the `MAIL`, `RCPT` and `DATA` go in one write.
