# Changelog

## Unreleased

- The SHA-256 of a download is made by `std.crypto.Hasher` (the SHA2 instructions) in place of the package's own portable code, which is removed.
- Needs Suraes 0.7 (its `crypto.Hasher`).

## 0.2.3

- Works with Suraes 0.7 too (`suraes = ">=0.4, <0.8"`). No change in the code.

## 0.2.2

- Works with Suraes 0.6 too (`suraes = ">=0.4, <0.7"`). No change in the code.

## 0.2.1

- Works with Suraes 0.5 too (`suraes = ">=0.4, <0.6"`). No change in the code.

## 0.2.0

Needs Suraes 0.4.

- `quote` now calls `std.url.percentEncode`. Needs Suraes 0.4. No behaviour difference.

## 0.1.0

The first release.

- **Downloads** (`hfHubDownload`, `Hub.download`) of models, datasets and spaces at a
  branch, a tag or a commit, into the cache of `huggingface_hub`
  (`models--org--name/{blobs,snapshots,refs}`, with relative links): Python, the Rust
  `hf-hub` crate and this package share one cache. `HF_HOME`, `HF_HUB_CACHE`,
  `HF_ENDPOINT`, `HF_TOKEN` (and `$HF_HOME/token`) and `HF_HUB_OFFLINE` are read as
  they are there; `localFilesOnly` and offline mode use the cache only.
- **One request for a file that is not cached**: the answer to the first `GET` carries the
  commit and the ETag, so no `HEAD` comes before it. A cached file costs one `HEAD`
  for a branch (to see that it did not move) and no request for a commit hash.
- **Resumable**: a cut download goes on from the bytes already on disk (`Range`), also
  when it was started by Python; a server that ignores `Range` is read from the start
  with the bytes already there skipped. Bytes arrive in a `.incomplete` file, which is
  renamed to the blob when it is whole.
- **Parallel for big files**: from 32 MB a file is fetched in parts over up to 8
  connections, each part written at its place; the parts that are done are recorded, so
  an interrupted parallel download goes on with the others.
- **SHA-256 of LFS files** is checked, by a second task that hashes the file while it
  arrives (a corrupt file is removed); other files are checked for their size.
- **Redirects** to the CDN as plain HTTPS; the token goes only to the Hub's host.
- **`snapshotDownload`** with `allow` and `ignore` patterns (as `fnmatch`, `onnx/` for a
  folder), parallel downloads with tasks, one request for the list of files with their
  sizes and checksums, files with the same content fetched once.
- **The API**: `modelInfo`, `datasetInfo`, `spaceInfo`, `listRepoFiles` (all pages of the
  tree), `fileExists`, `Hub.metadata`.
- **Safetensors**: `safetensorsHeader(path)` and `remoteSafetensorsHeader(repo, file)`
  (a `Range` request for the first 64 KB: tensors, types, shapes and metadata without the
  weights), with the checks of the format.
- **The cache**: `scanCache`, `deleteCachedRepo`, `tryToLoadFromCache`.
- **`mockhub`**: a small Hub on the loopback (resolve, LFS redirects with `Range`, the API
  and the tree in pages) for tests of programs that use the package.
- Not in this release: uploads (`create_commit`), the Xet protocol itself (Xet files are
  fetched from the HTTPS addresses the Hub gives for them), `login`.
