# Changelog

## Unreleased

- Faster small frames: the Huffman tree of a block is built and described with far less
  work (the weights are no longer read back after writing, the sort, merge and code passes
  are branch-free, tables of the sequences are only built when they can beat the default),
  and the decoder builds its Huffman table by weight class. Frames are byte for byte as before.
- Faster on files: the loops that find matches (levels 1 to 4), that write the sequences and that read
  them back are functions of their own that call nothing, so what they work with stays in registers.
  Compressing at level 1 takes about a third less processor time, level 3 and decompressing up to a
  fifth less. Frames are byte for byte as before.
- **Decompressing is ahead of libzstd**: 10 to 15% fewer cycles than before on files and small frames. The three
  tables of a block share one block of memory, the Huffman streams keep a mark in the word instead of a count of
  its bits, and tables are built with half the work.
- **Compressing at level 3 takes about a tenth less**: the search looks the next position up one step ahead.
  Frames of level 3 are a little smaller, and no longer byte for byte as before; those of level 1 are.
- Faster reading of small frames: the weights of a Huffman tree are read, and its table is filled, by
  loops of their own, and the end of a stream loads a new word only when it needs one.

## 0.2.0

- **Levels 5 to 12**: libzstd's greedy (5), lazy (6, 7) and lazy2 (8 to 12) match finders,
  over chains of the earlier positions with the same hash, with its settings for each
  level. Sizes at most about 2% above `zstd` at the same level. A level above 12 is taken as 12
  (it was 4).
- **Dictionaries**: `zstd.dictionary(bytes)` reads a dictionary of `zstd --train` or takes
  any bytes as one; `Compressor`, `Decompressor`, `compress` and `decompress` take
  `dictionary=`. Frames reach back into it and start with its tables and distances, and
  the frame carries its number. A frame made with another dictionary, or read without
  one, gives `ZstdError.dictionary(number)` as before.
- **In pieces**: `zstd.Reader` decodes a stream as its bytes arrive, in memory bounded by
  the frame's window (`maxWindow`, and the new `ZstdError.window`); `zstd.Writer` writes a
  frame for every `frameSize` bytes, with `flush` and `finish`.
- A block's tables may now be the ones the reader already has (from the dictionary), and
  its literals may be written with the reader's Huffman tree.
- `Compressor` has a `dictionary` field, and `ZstdError` a `window` case: a `when` over
  every case of `ZstdError` needs it.

## 0.1.0

The first version: Zstandard (RFC 8878) in Suraes, with no C library.

- **Reading** every frame of the format: all block kinds, Huffman literals in one or four
  streams, tables that are described, default, of one symbol, or taken over from the block
  before, frames with and without content size and checksum, several frames in a row, and
  frames to skip. `maxSize` limits what a result may grow to.
- **Writing** at levels 1 to 4: libzstd's `fast` (1, 2) and `dfast` (3, 4) match finders,
  Huffman-coded literals, the cheaper of the default and a described table for each kind
  of code, blocks of one repeated byte, an optional XXH64 checksum.
- `Compressor` and `Decompressor`, which keep their tables between calls and can write to
  the end of a list; `contentSize`, `isFrame`, `bound`.
- `ZstdError`: `notZstd`, `truncated`, `corrupt`, `tooLarge`, `dictionary`, `checksum`.

Not done in 0.1.0: dictionaries, levels above 4, reading and writing in pieces, WebAssembly.
