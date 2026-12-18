# Benchmarks

The same workloads in suraes (this package), Python (`huggingface_hub`), and Rust (the `hf-hub`
crate). Every run is a new process with its own `HF_HOME` in a scratch folder (the real cache is
never touched) and no token. `run.py` times it from outside with `/usr/bin/time -l`: wall time,
CPU time (user + system) and the peak resident set; clients run in turns, so a slow minute of the
network is shared by all of them. Medians are reported.

| Workload | What it does |
|---|---|
| cold | one safetensors file, cache empty: `sentence-transformers/all-MiniLM-L6-v2/model.safetensors`, 90.9 MB (Xet-backed, redirected to a CDN) |
| snapshot | the 11 `*.json` and `*.txt` files of `hf-internal-testing/tiny-stable-diffusion-pipe` (30 KB in all: the cost of a request for each file) |
| warm | 20 lookups of a cached file (`gpt2` `config.json`), each asking the Hub if the branch moved (one `HEAD`; the Rust crate answers from the cache and sends nothing) |
| offline | 2,000 lookups of a cached file, no request |
| startup | the program that loads the library and does nothing |

The clients:

| Client | What runs |
|---|---|
| suraes | `suraes/`, this package (`verify=true`, 8 connections for a file of 32 MB or more) |
| suraes (no verify) | the same with `HFBENCH_VERIFY=0`: no SHA-256, as the others do |
| python | `huggingface_hub` 2.8 with its default downloader (`hf_xet` for Xet files) |
| python (no xet) | `HF_HUB_DISABLE_XET=1`: one connection over plain HTTPS |
| python (xet, high-perf) | `HF_XET_HIGH_PERFORMANCE=1`: `hf_xet` using all the machine's bandwidth and cores (`hf_transfer`, which it replaces, is ignored by `huggingface_hub` 2.x) |
| rust sync | `hf-hub` 0.4, `api::sync` (one connection) |
| rust tokio | `hf-hub` 0.4, `api::tokio` (parts in parallel) |

## Running

```sh
python3 -m venv venv && venv/bin/pip install huggingface_hub hf_transfer
(cd suraes && suraes build -o build/hfbench)
(cd rust && cargo build --release)
HFBENCH_PY=$PWD/venv/bin/python ./run.sh --work /some/scratch/folder                   # huggingface.co
python3 server/server.py /some/folder/with/files 0                                   # prints a port
HFBENCH_PY=… ./run.sh --local PORT --work /some/scratch/folder                        # a local Hub
```

`run.sh` takes a lock folder (`HFBENCH_LOCK`) while it runs, so that benchmarks of several
programs on one machine do not disturb each other. Against huggingface.co a run downloads the 91 MB
file once for each client and repetition; the network of the machine, not the clients, limits
that workload. `--local` serves a 300 MB file and 61 small ones from `server/server.py`, which
sends with `sendfile` and is never the slow side, so the cost of each client shows.

## Results

`results/loopback.json` and `results/huggingface.json` are what `run.py` wrote (every run, not only the
medians); `results/*.md` are `python3 report.py results/….json`. Notes on how they were taken:

- The `huggingface.co` runs were made from one machine whose link to the CDN gave 3–4 MB/s (so they say
  little about throughput, which the link decided) and with few repetitions to spare the Hub's bandwidth:
  5 for the small workloads, 2 for the 91 MB file (1 for `python (no xet)` and `rust sync`). The
  `python (xet, high-perf)` client is in the harness but was not run against the Hub.
- On the loopback the Python clients are all the same (Xet is switched off because the stand-in Hub
  does not speak it), so the table shows one `python` row.
- `huggingface_hub` 2.8 no longer uses `hf_transfer` (it says so when `HF_HUB_ENABLE_HF_TRANSFER` is set); the
  parallel downloader of Python is now `hf_xet`.
