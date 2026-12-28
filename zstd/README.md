# zstd

<p>
  <a href="CHANGELOG.md"><img alt="version 0.2.0" src="https://img.shields.io/badge/zstd-v0.2.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="needs" src="https://img.shields.io/badge/needs-nothing-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**Zstandard ([RFC 8878](https://www.rfc-editor.org/rfc/rfc8878)) without a C library.**
`.zst` files, `Content-Encoding: zstd`, and the compression that Kafka, ClickHouse, MongoDB
and many other protocols use. What this package writes, the `zstd` program and every other
implementation read; what they write, at any level, this package reads. Levels 1 to 12,
dictionaries, and reading and writing in pieces. The design is libzstd's: its `fast`,
`dfast`, greedy and lazy match finders, Huffman-coded literals in four streams that are
read side by side, and one word per state of a sequence table.

```sh
suraes add zstd                 # or zstd@0.2.0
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
| `zstd.compress(data, level: 3, checksum: false, dictionary: nil) -> [UInt8]` | `data` as one frame, which says how long its content is |
| `zstd.decompress(data, maxSize: -1, dictionary: nil) -> Result[[UInt8], ZstdError]` | the content of one frame, or of several one after the other |
| `zstd.Compressor(level: , checksum: , dictionary: )` | keeps its tables and buffers between calls: `compress(data)`, and `compressTo(data, from, to, &out)`, which writes to the end of a list |
| `zstd.Decompressor(dictionary: )` | the same for reading: `decompress(data, maxSize: )` and `decompressTo(data, from, to, &out, maxSize: )` |
| `zstd.dictionary(bytes) -> Result[Dictionary, ZstdError]` | a dictionary from a file of `zstd --train`, or from any bytes like the data to come |
| `zstd.Reader(dictionary: , maxWindow: )` | reads a stream in pieces: `read(bytes)` gives what they decode to, `atEnd()` says whether a frame just ended |
| `zstd.Writer(level: , checksum: , dictionary: , frameSize: )` | writes a stream in pieces: `write(bytes)`, `flush()`, `finish()` |
| `zstd.contentSize(data) -> Int?` | how many bytes the first frame holds, when its header says so |
| `zstd.isFrame(data)`, `zstd.bound(n)` | whether bytes start with a frame; the most bytes that `n` bytes compress to |

The [kafka](../kafka/) package and the [clickhouse](../clickhouse/) package use it for their
zstd batches and frames.

**Reading** takes everything the format has, whoever wrote it: every level of `zstd`
(1 to 22, `--ultra`, `--long`), frames with and without a content size or a checksum,
several frames in a row, frames to skip, blocks of every kind, tables that a block takes
over from the block before, and frames made with a dictionary.

**Writing** has levels 1 to 12, with libzstd's match finders and its settings for each:

| Level | How matches are found |
|---|---|
| 1, 2 | `fast`: one hash table, two positions a turn |
| 3 (the default), 4 | `dfast`: a table of long and a table of short matches |
| 5 | greedy: a chain of the earlier positions with the same hash, the longest match among 8 of them |
| 6, 7 | lazy: chains of 8 and 16, and a match waits one position for a better one |
| 8 to 12 | lazy2: it waits two positions, over chains of 16 to 64 and a window of up to 4 MB |

On the files measured the results are at most about 2% larger than what `zstd` gives at
the same level, and 4% on small messages with a trained dictionary (see the
benchmarks). A higher level is taken as 12 (libzstd's levels 13 to 22 use binary trees and
an optimal parse, which are not here), a lower one as 1.

**Not done** (they are errors or absent, never faked): levels above 12; training a
dictionary (`zstd --train` does that; this package reads its file); a `Writer` that keeps
matches across its frames (each frame of `frameSize` bytes is on its own); more than one
thread; WebAssembly (the inner loops read memory directly).

## Dictionaries

Small messages that are alike compress badly one by one: each is too short to repeat
itself. A dictionary holds bytes like theirs, and every frame reaches back into it:

```suraes
let dictionary = zstd.dictionary(fs.readBytes("events.dict")?)?
let pack = zstd.Compressor(dictionary: some(dictionary))
let unpack = zstd.Decompressor(dictionary: some(dictionary))
let frame = pack.compress(message)
let back = unpack.decompress(frame)?
```

`zstd --train samples/* -o events.dict` makes a dictionary from samples: it holds the bytes
they share, and the tables and distances a frame starts with, which this package reads and
writes with. Any other bytes work as a dictionary too (some messages one after the other).
In [examples/dictionary.sur](examples/dictionary.sur) 1,000 events of 133 bytes are
115,175 bytes as a frame each and 27,352 with a dictionary of fifty earlier ones. The reader
needs the same dictionary: a frame says the number of the one it was made with, and without
it `decompress` gives `ZstdError.dictionary(number)`. A dictionary is worked out once and
never changes, so one serves every compressor, decompressor and task.

## In pieces

`compress` and `decompress` hold the whole content in memory. For a socket or a large file,
a `Reader` takes the compressed bytes as they arrive and gives back what they hold; it
keeps only the last bytes a match can still reach (the frame's window, 4 MB at most for
what this package writes), whatever the length of the stream:

```suraes
let r = zstd.Reader()
while let some(chunk) = conn.read()? {
    handle(r.read(chunk)?)
}
if !r.atEnd() {
    // the stream stopped inside a frame
}
```

`maxWindow` (128 MB, as the `zstd` program allows) refuses a frame that asks for more
memory than that. A `Writer` goes the other way: `write` returns compressed bytes when a
frame of `frameSize` bytes (4 MB) is full, `flush` ends the current frame so that the other
side can read what was written so far, and `finish` ends the stream. Frames one after the
other are one stream to every reader; with frames of 4 MB the result is about 1% larger
than one frame of everything. [examples/pieces.sur](examples/pieces.sur) packs and unpacks
a file 64 KB at a time.

## Data from someone else

A frame of 3 KB can hold 100 MB. `maxSize` is the most bytes a result may have, and a frame
that holds more is refused before any of it is made:

```suraes
when zstd.decompress(body, maxSize: 1_000_000) {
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
let pack = zstd.Compressor(level: 1)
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
thread, the best time of each workload, on one machine (Apple M5, macOS). **An early run**
of version 0.1.0 (levels 1 and 3): the machine was busy with other work, so the official
numbers, and the speed of levels 5 to 12, are still to come.
[bench/](bench/) has the programs and how to run them, and
[bench/RESULTS.md](bench/RESULTS.md) every table. The inputs are 10 MB of log lines, 10 MB
of JSON rows, 9 MB of Suraes source and 8 MB of numbers.

| | Suraes | libzstd (C) | klauspost (Go) | ruzstd (Rust) |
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

The sizes of the higher levels, in bytes, against the `zstd` program at the same level:

| | level 5 | 7 | 9 | 12 |
|---|---:|---:|---:|---:|
| the log, Suraes | 2,060,515 | 1,827,749 | 1,757,002 | **1,692,793** |
| the log, `zstd` | **2,030,203** | **1,819,954** | **1,753,493** | 1,694,375 |
| the rows, Suraes | 2,239,072 | 2,081,505 | 2,063,307 | **1,958,205** |
| the rows, `zstd` | **2,219,025** | **2,078,289** | **2,061,295** | 1,959,160 |
| the source, Suraes | 2,216,819 | 2,075,642 | 2,012,380 | 1,955,956 |
| the source, `zstd` | **2,193,776** | **2,059,290** | **1,995,541** | **1,953,711** |

## Checked against

- `tests/data`: frames written by `zstd` 1.6.0 at levels 1 to 22 from text, numbers, noise,
  runs and mixes, with several frames and a frame to skip, and frames made with a trained
  and with a plain dictionary; each must decode to bytes with the right length and CRC-32,
  whole and in pieces.
- Every frame this package writes in the tests is read back, at every level, from 0 bytes
  to 1.3 MB, with and without a dictionary. While it was written, `zstd -d` also read back
  its output for 14 files at levels 1 to 12, 160 frames made with a dictionary and the
  streams of the `Writer`; and this package read 107 files of `zstd` (levels 1 to 22,
  `--long`, streamed) whole and in pieces, and 120 of its frames made with a dictionary.
- Broken data: every cut of a frame, wrong checksums, and thousands of random changes.

```sh
suraes test        # 12 tests, no server and no other program needed
```
