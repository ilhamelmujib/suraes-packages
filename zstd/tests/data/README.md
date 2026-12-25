# Frames for the tests

Made with the `zstd` program, version 1.6.0, from bytes that a script generated (a log of
40,000 and of 300,000 bytes, numbers, a mix with noise and zeros, runs of one byte, noise).
The name says the input and the level; `tests/zstd_test.sur` has the size and the CRC-32
of each input.

- `frames.zst`: a frame of level 3, a frame to skip (`hello world`), a frame of level 19.
- `dict.zst`: made with a dictionary (`zstd --train`), which this package does not read
  yet: the test checks that it says so, with the dictionary's number.
