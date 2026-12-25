# zstd

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/zstd-v0.1.0-c9a45c?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-nothing-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Zstandard ([RFC 8878](https://www.rfc-editor.org/rfc/rfc8878)) without a C library.**
`.zst` files, `Content-Encoding: zstd`, and the compression that Kafka, ClickHouse, MongoDB
and many other protocols use. What this package writes, the `zstd` program and every other
implementation read; what they write, at any level, this package reads. The design is
libzstd's: its `fast` and `dfast` match finders, Huffman-coded literals in four streams
that are read side by side, and one word per state of a sequence table.

```sh
suraes add zstd                 # or zstd@0.1.0
```

## Quick start

```suraes
import pkg.zstd

fun main() -> Result[(), zstd.ZstdError] {
    let text = "to be or not to be, that is the question; to be or not to be".bytes()
    let packed = zstd.compress(text)
    print(packed.count < text.count)              // true
    print(zstd.decompress(packed)? == text)       // true
    ok(())
}
```

## What it does

| | |
|---|---|
| `zstd.compress(data, level=3, checksum=false) -> [UInt8]` | `data` as one frame, which says how long its content is |
| `zstd.decompress(data, maxSize=-1) -> Result[[UInt8], ZstdError]` | the content of one frame, or of several one after the other |
| `zstd.Compressor(level=, checksum=)` | keeps its tables and buffers between calls: `compress(data)`, and `compressTo(data, from, to, &out)`, which writes to the end of a list |
| `zstd.Decompressor()` | the same for reading: `decompress(data, maxSize=)` and `decompressTo(data, from, to, &out, maxSize=)` |
| `zstd.contentSize(data) -> Int?` | how many bytes the first frame holds, when its header says so |
| `zstd.isFrame(data)`, `zstd.bound(n)` | whether bytes start with a frame; the most bytes that `n` bytes compress to |

The [kafka](../kafka/) package (0.3.0) and the [clickhouse](../clickhouse/) package (0.2.0)
use it for their zstd batches and frames.

**Reading** takes everything the format has, whoever wrote it: every level of `zstd`
(1 to 22, `--ultra`, `--long`), frames with and without a content size or a checksum,
several frames in a row, frames to skip, blocks of every kind, and tables that a block
takes over from the block before.

**Writing** has levels 1 to 4. Levels 1 and 2 use libzstd's `fast` match finder, 3 (the
default) and 4 its `dfast`; the results are within 1% of the size `zstd` gives at the
same level (see the benchmarks). A higher level is taken as 4, a lower one as 1.

**Not done** (they are errors or absent, never faked): dictionaries (a frame that needs
one is refused with `ZstdError.dictionary(id)`); levels above 4 (the lazy and optimal
match finders); reading or writing in pieces (a frame is made from, and decoded into,
one list); more than one thread; WebAssembly (the inner loops read memory directly).

## Data from someone else

A frame of 3 KB can hold 100 MB. `maxSize` is the most bytes a result may have, and a frame
that holds more is refused before any of it is made:

```suraes
when zstd.decompress(body, maxSize=1_000_000) {
    .ok(plain) -> use(plain)
    .err(.tooLarge(limit)) -> reject("more than {limit} bytes")
    .err(e) -> reject(e.message())
}
```

Every length and distance in the data is checked against the input and the output before
it is used, so broken or hostile data gives a `ZstdError` and never a read or a write out of
bounds. The tests cut frames at every byte and change bytes at random, and
a run of about 700,000 broken frames made from 180 good ones ended without a crash. With
`checksum=true` a frame ends with the XXH64 of its content, which this and every other
reader check.

## Many small messages

A `Compressor` and a `Decompressor` keep their tables, so one of each serves a whole
connection or queue ([examples/messages.sur](examples/messages.sur)). They are classes
and not for two tasks at once: give each task its own.

```suraes
let pack = zstd.Compressor(level=1)
var out: [UInt8] = []
for message in batch {
    out.truncate(0)
    let n = pack.compressTo(message, 0, message.count, &out)
    send(out)
}
```

## Benchmarks

The same workloads with [libzstd](https://github.com/facebook/zstd) 1.6.0 (C, through
Rust's `zstd` crate 0.13.6), [klauspost/compress](https://github.com/klauspost/compress)
1.21.0 (Go) and [ruzstd](https://github.com/KillingSpark/zstd-rs) 0.8.3 (Rust, no C), one
thread, the best time of each workload, on one machine (Apple M5, macOS). **An early run:**
the machine was busy with other work, so the official numbers are still to come.
[bench/](bench/) has the programs and how to run them, and
[bench/RESULTS.md](bench/RESULTS.md) every table. The inputs are 10 MB of log lines, 10 MB
of JSON rows, 9 MB of suraes source and 8 MB of numbers.

| | suraes | libzstd (C) | klauspost (Go) | ruzstd (Rust) |
|---|---:|---:|---:|---:|
| compress the log, level 1 (MB/s) | 288 | **465** | 339 | 113 |
| … how many times smaller | **4.93×** | **4.93×** | 4.63× | 3.44× |
| compress the log, level 3 (MB/s) | 252 | **366** | 296 | |
| … how many times smaller | 4.74× | **4.80×** | 4.77× | |
| compress the source, level 3 (MB/s) | 187 | **251** | 227 | |
| decompress the log (MB/s) | 1,007 | 1,278 | **1,606** | 396 |
| decompress the source (MB/s) | 845 | 1,002 | **1,189** | 327 |
| decompress the numbers (MB/s) | 828 | **1,193** | 774 | 265 |
| 20,000 JSON messages, compress at level 3 (messages/s) | 141,724 | 234,452 | **278,999** | |
| … bytes of all the frames | **3,131,117** | 3,177,757 | 3,489,482 | 4,280,118 (level 1) |
| 20,000 JSON messages, decompress (messages/s) | 318,056 | 497,184 | **742,075** | 560,218 |

Where it stands: it is **not the fastest**. Its sizes are libzstd's at level 1 (the same to
two decimals on all four inputs) and within 1.3% at level 3, smaller than klauspost's at
level 1 on the log and the rows, and its frames of small messages are the smallest of the four. It is 2 to 3 times
as fast as ruzstd, the other implementation without C, in both directions on the large
inputs, and writes much smaller frames. Against libzstd it compresses at 53 to 75% of the
speed and decompresses at 69 to 84%; klauspost is 15 to 78% faster at compression and, but
for the numbers, 41 to 59% faster at decompression. Small messages are where it is furthest
behind: building the Huffman and FSE tables of each frame takes most of the time, and it
decodes them slower than all three. The algorithms are the same as libzstd's; what is left
is the code of the inner loops (every shift and addition is checked) and the table building.

## Checked against

- `tests/data`: frames written by `zstd` 1.6.0 at levels 1 to 22 from text, numbers, noise,
  runs and mixes, with several frames and a frame to skip; each must decode to bytes with
  the right length and CRC-32.
- Every frame this package writes in the tests is read back, at every level, from 0 bytes
  to 1.3 MB; while it was written, 56 files at four levels were also read back by `zstd -d`
  and 107 files of `zstd` (levels 1 to 22, `--long`, streamed) by this package.
- Broken data: every cut of a frame, wrong checksums, and thousands of random changes.

```sh
suraes test        # 8 tests, no server and no other program needed
```
