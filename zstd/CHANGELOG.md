# Changelog

## 0.1.0

The first version: Zstandard (RFC 8878) in suraes, with no C library.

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

Not done yet: dictionaries, levels above 4, reading and writing in pieces, WebAssembly.
