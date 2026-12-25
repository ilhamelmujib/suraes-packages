# Frames for the tests

Made with the `zstd` program, version 1.6.0, from bytes that a script generated (a log of
40,000 and of 300,000 bytes, numbers, a mix with noise and zeros, runs of one byte, noise).
The name says the input and the level; `tests/zstd_test.sur` has the size and the CRC-32
of each input.

- `frames.zst`: a frame of level 3, a frame to skip (`hello world`), a frame of level 19.

- `trained.dict`: a dictionary that `zstd --train` made from 600 JSON messages; `plain.dict`:
  forty such messages one after the other, used as a dictionary of plain bytes.
- `small-…` (a message of 123 bytes) and `batch-…` (forty messages, 5,652 bytes): frames
  made with `-D trained.dict` or `-D plain.dict` at the level in the name.
- `dict.zst`: made with another dictionary, which is not here: the test checks that it is
  refused with that dictionary's number.
