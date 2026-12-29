<h1 align="center">Suraes + Hugging Face Hub</h1>

<p align="center">
  <a href="CHANGELOG.md"><img alt="version 0.2.3" src="https://img.shields.io/badge/hf-v0.2.3-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="C libraries" src="https://img.shields.io/badge/C%20libraries-none-0e1512?style=flat-square">
  <img alt="cache" src="https://img.shields.io/badge/cache-shared%20with%20huggingface__hub-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

<h3 align="center">Models and datasets from the Hugging Face Hub, into the cache Python already uses.</h3>

<p align="center">
  Resumable, checked, parallel for big files, one request for a file that is not cached.<br>
  HTTP/1.1 over <code>std.tls</code>, in Suraes: no libcurl, no OpenSSL, no Python.
</p>

```sh
suraes add hf                  # or hf@0.2.2
```

hf 0.2 needs Suraes 0.4. With Suraes 0.3, use hf 0.1.0:
`suraes add hf --git https://github.com/ilhamelmujib/suraes-packages.git --tag hf-v0.2.3 --dir hf`.

## Quick start

```suraes
import pkg.hf

fun main() -> Result[(), Error] {
    // one file: its path in the cache (…/hub/models--gpt2/snapshots/<commit>/config.json)
    let path = hf.hfHubDownload("gpt2", "config.json")?
    print(path)

    // a repository without its weights: patterns as in Python's fnmatch, `onnx/` for a folder
    let dir = hf.snapshotDownload("hf-internal-testing/tiny-random-bert", ignore=["*.bin", "*.h5", "onnx/"])?
    print(dir)

    // the tensors of a safetensors file without downloading it (one Range request)
    let header = hf.remoteSafetensorsHeader("hf-internal-testing/tiny-random-bert", "model.safetensors")?
    print("{header.tensors.count} tensors, {header.parameters()} parameters")
    ok(())
}
```

The cache is the one of `huggingface_hub`: what Python or the Rust `hf-hub` crate downloaded
is found by this package, and the other way round. `HF_HOME`, `HF_HUB_CACHE`, `HF_ENDPOINT`,
`HF_TOKEN` (or the file `$HF_HOME/token`) and `HF_HUB_OFFLINE=1` mean what they mean there.
The token is sent to the Hub's host only (not to the CDN it redirects to) and is never printed.

## Benchmarks

Measured on one Apple M-series Mac (macOS), medians of 5–7 runs, each run a new process with its own
`HF_HOME` and no token. The programs, the harness and how to repeat it are in [bench/](bench/); the
clients are `huggingface_hub` 2.8 (with `hf_xet`), and the Rust crate `hf-hub` 0.4 (sync and tokio).
Two tables, because two different things limit a download.

**A Hub on the loopback** (`bench/server/server.py`, which sends with `sendfile`, so the network and the server are
never the slow side and the cost of each client shows). Lower is better.

| | Suraes | Suraes<br><sub>verify off</sub> | Python<br><sub>huggingface_hub</sub> | Rust<br><sub>hf-hub sync</sub> | Rust<br><sub>hf-hub tokio</sub> |
|---|---:|---:|---:|---:|---:|
| program start, nothing else (ms) | **3** | **3** | 16 | 5 | 4 |
| one cached file looked up, in a new process (ms) | **3** | **3** | 119 | 5 | 4 |
| 2,000 lookups of a cached file in one process (µs each) | **2** | **2** | 40 | 10 | 10 |
| a lookup that asks the Hub if the branch moved (µs)¹ | 144 | 132 | 522 | 12 | 11 |
| snapshot of 61 small files (ms) | **14** | **13** | 193 | 39 | 31 |
| one 300 MB file, cold cache (s) | 1.18 | **0.07** | 0.30 | 0.20 | 0.13 |
| ↳ CPU time (s) | 1.25 | **0.09** | 0.25 | 0.17 | 0.08 |
| ↳ peak memory (MB) | 8 | 7 | 352 | 8 | 28 |

¹ The Rust crate answers from the cache and sends no request; Suraes and Python send one `HEAD`.

**huggingface.co**, from this machine, whose link to the CDN gave 3–4 MB/s however many connections were
used (4 connections of `curl` shared the same 3.5 MB/s), so the downloads are limited by the link and the
clients are close. Repetitions were few (one 91 MB file costs 25 s and 91 MB of the Hub's bandwidth: n=2
for the file; the rest 5), so differences of 10–15% are inside the variation between runs.

| | Suraes | Python<br><sub>default (Xet)</sub> | Python<br><sub>no Xet</sub> | Rust<br><sub>sync</sub> | Rust<br><sub>tokio</sub> |
|---|---:|---:|---:|---:|---:|
| a lookup that asks the Hub (ms) | 313 | 319 | – | – | – |
| 11 small files of a repository (s) | **1.44** | 1.86 | – | 7.74 | 1.46 |
| ↳ CPU time (s) | 0.53 | 0.29 | – | **0.05** | 0.11 |
| `model.safetensors` of all-MiniLM-L6-v2, 91 MB (s) | 27.2 | **23.4** | 26.1 | 29.0 | 26.3 |
| ↳ CPU time (s) | 2.04 | 0.86 | 0.85 | 0.50 | **0.41** |
| ↳ peak memory (MB) | 28 | 154 | 105 | **13** | 25 |

What this says, without rounding in our favour:

- **Where the client is the cost** (the loopback table) Suraes is the fastest or tied in everything that is not
  hashing: it starts in 3 ms, a lookup in a cache is 2 µs (it remembers the commit of a branch for the life
  of a `Hub`; the first read of the `refs` file is 25 µs), 61 small files take 14 ms, and a 300 MB file is on
  disk in 0.07 s, 1.7× faster than Rust's tokio client, at 7 MB of memory against Python's 352.
- **The SHA-256 check costs.** With `verify=true` (the default) the file is hashed while it arrives, at about
  250 MB/s in Suraes code, which no other client does (they check the size only): on the loopback that is
  the 1.18 s, and a link faster than 250 MB/s would be held to that. Over a link of 100 MB/s or less it overlaps
  the download and adds CPU time (about 0.4 s per 100 MB), not waiting. `verify=false` is the like-for-like row.
- **On the real network we are tied or a little behind, and use more CPU.** Python's default client is the
  fastest here (about 14% in both pairs of runs): the Xet protocol it uses moves compressed chunks, which
  helps on a slow link, and plain HTTPS cannot do that. The CPU of Suraes is higher than Rust's and Python's:
  TLS in `std.tls` costs about 10 ms of CPU for each MB it receives (measured on 8 MB) and 20 ms for each
  handshake, and a big file uses 8 connections.

CPU and memory are `user + sys` and the peak resident set from `/usr/bin/time -l`.


## What it does

| | |
|---|---|
| One file | `hf.hfHubDownload(repo, filename, revision="main", repoType="model", cacheDir=, token=, endpoint=, localFilesOnly=false, forceDownload=false, connections=8, verify=true)` → the path in the snapshot. `repoType` is `"model"`, `"dataset"` or `"space"`; `revision` a branch, a tag (`"refs/pr/1"` too) or a commit hash |
| A repository | `hf.snapshotDownload(repo, revision=, repoType=, allow=[…], ignore=[…], workers=8, …)` → the folder of the snapshot. Patterns are shell patterns (`*.safetensors`, `onnx/`) |
| The Hub's API | `hf.modelInfo(repo)`, `datasetInfo`, `spaceInfo` → `RepoInfo` (`sha`, `tags`, `gated`, `files` with sizes and SHA-256); `hf.listRepoFiles(repo, folder=, recursive=)` (all pages); `Hub.fileExists`, `Hub.metadata` |
| Safetensors | `hf.safetensorsHeader(path)`, `hf.remoteSafetensorsHeader(repo, file)` → `Header` (`metadata`, `tensors` with `dtype`, `shape` and byte range, `parameters()`), checked as the format requires |
| The cache | `hf.scanCache()` → repositories, revisions, refs, sizes; `hf.deleteCachedRepo(repo)`; `hf.tryToLoadFromCache(repo, file)` (no request) |
| Settings | `hf.hub(endpoint=, cacheDir=, token=, offline=, connections=, verify=, parallelFrom=, timeout=)` → a `Hub` that keeps its connections open for the next request; `hub.download`, `hub.snapshot`, `hub.info`, `hub.listFiles`, … take the same arguments as the functions; `hub.close()` |
| Environment | `hf.cacheDir()`, `hf.endpoint()`, `hf.isOffline()` |

### How a download goes

1. A file that is in the cache costs nothing when `revision` is a commit hash, and one `HEAD`
   for a branch or a tag (to see that it still points to the cached commit). When the Hub cannot be
   reached the cached file is the answer. With `localFilesOnly=true` or `HF_HUB_OFFLINE=1` no request is made.
2. A file that is not cached is asked for with one `GET`: the answer carries the commit and the
   ETag, so a small file arrives with it and a `HEAD` is not needed before. For an LFS file the answer is
   a redirect to the CDN (an HTTPS address, Xet files included); the bytes come from there.
3. The bytes go to `blobs/<etag>.incomplete`. A download that was cut goes on from the size of that
   file (`Range`), whoever started it. A file of 32 MB or more is fetched in parts over up to 8
   connections, each at its place in the file; parts that are done are recorded in `<etag>.incomplete.chunks`
   and are not fetched again after an interruption.
4. A second task computes the SHA-256 while the file arrives; for an LFS file the ETag is that SHA-256, so
   the check costs no extra pass. A file with another size or SHA-256 is removed and the call returns
   `HfError.integrity`. (Other files are checked for their size: their ETag is a git object id.)
5. The file is renamed to `blobs/<etag>`, and `snapshots/<commit>/<file>` becomes a relative link to it
   (`../../blobs/<etag>`), `refs/<revision>` holds the commit: the layout of `huggingface_hub`.

`snapshotDownload` asks the Hub once for the files with their sizes and checksums
(`/api/models/<repo>/revision/<revision>?blobs=true`), skips the ones that are in the cache,
fetches each different blob once, and runs `workers` downloads at a time, the biggest first.

### Errors

Every function returns `Result[…, HfError]`; `HfError` has `network`, `http(status, message)`,
`notFound`, `auth` (401/403), `offline`, `integrity`, `io` and `invalid`. A file name that comes from the Hub
and would leave the cache (`..`, an absolute path) is refused.

```suraes
when hf.hfHubDownload("org/private-model", "config.json") {
    ok(path) -> print(path)
    err(e) -> print(e.message())     // hf: not authorized: org/private-model/config.json (…)
}
```

Import the types from the modules of the package: `import pkg.hf.errors.{HfError}`,
`import pkg.hf.api.{Hub, RepoInfo, RepoFile}`, `import pkg.hf.safetensors.{Header, TensorInfo}`,
`import pkg.hf.scan.{CachedRepo}`.

### Testing a program that uses it

`pkg.hf.mockhub` is a small Hub on the loopback (resolve, LFS redirects to a CDN that takes `Range`,
the model API and the tree in pages), the one the tests of this package use:

```suraes
import pkg.hf
import pkg.hf.mockhub.{Entry, withMock}

@test
fun downloadsFromTheMock() -> Result[(), Error] {
    let files = [Entry(repo="acme/tiny", name="config.json", body="{{}}".bytes(), lfs=false)]
    withMock(files, { m ->
        let h = hf.hub(endpoint=m.base(), cacheDir=".cache-test", token="", offline=false)
        let path = h.download("acme/tiny", "config.json")?
        assert(path.endsWith("config.json"))
        h.close()
        ok(())
    })
}
```

## Not in 0.1

- **Uploads** (`create_commit`, LFS upload, `create_repo`): this release downloads.
- **The Xet protocol**: files stored in Xet are fetched from the HTTPS addresses the Hub redirects
  to (which serve the whole file and `Range`), not with Xet's chunk deduplication.
- **`login`**: the token comes from `HF_TOKEN`, the token file, or an argument.
- Cache locks between processes (`filelock` in Python): two processes that download the same blob at
  the same time write the same `.incomplete` file; start one after the other.
- Progress reports: the library does not print.
- With Suraes 0.3 `std.file` has no read-only mode, so a file is opened for reading and writing: `safetensorsHeader`, the
  size checks and the SHA-256 task need the files to be writable by the user (the ones the package makes are).
- Windows: snapshots hold copies of the blobs, not links (the code for it is not tested).

## Tests

```sh
cd hf && suraes test                    # no network: a mock Hub on the loopback
HF_NET_TESTS=1 suraes test              # and a few small files of huggingface.co
```

`bench/` has the programs and the harness of the benchmarks above, how to run them, and `bench/results/` the measurements.

## Trademarks

This is an independent client for [the Hugging Face Hub](https://huggingface.co/), written by the Suraes project. It is not made by,
affiliated with, endorsed or sponsored by Hugging Face. Hugging Face is a trademark of Hugging Face, Inc.
