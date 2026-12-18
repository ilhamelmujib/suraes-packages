#!/usr/bin/env bash
# Build every server and run the whole benchmark (macOS; also works on Linux with wrk installed).
# Usage: ./run-macos.sh            build + run all
#        SKIP_BUILD=1 ./run-macos.sh
#        ONLY=suraes,actix WORKLOADS=plaintext,json ROUNDS=1 ./run-macos.sh
# Needs: suraes (set SURAES_BUILD to the directory holding the `suraes` binary if not on PATH),
#        cargo, go, node + npm, python3, wrk.
set -euo pipefail
cd "$(dirname "$0")"
BENCH=$PWD

if [ -z "${SKIP_BUILD:-}" ]; then
  echo "== suraes"
  (cd suraes && PATH="${SURAES_BUILD:+$SURAES_BUILD:}$PATH" suraes build)
  echo "== rust (actix-web, axum)"
  (cd rust && cargo build --release)
  echo "== go (net/http, fiber)"
  (cd go && mkdir -p bin && go build -o bin/nethttp ./nethttp && go build -o bin/fiber ./fiber)
  echo "== node (fastify)"
  (cd node && npm install --no-audit --no-fund --silent)
  echo "== python (fastapi + uvicorn[uvloop,httptools]) in a venv"
  [ -d python/venv ] || python3 -m venv python/venv
  python/venv/bin/pip install -q -r python/requirements.txt
fi

# wrk: PATH, or Homebrew
if ! command -v wrk >/dev/null 2>&1 && [ -x "$(brew --prefix 2>/dev/null)/bin/wrk" ]; then
  export WRK="$(brew --prefix)/bin/wrk"
fi

# Timed runs take a lock so two benchmarks never overlap (see BENCH_LOCK in run.py).
export BENCH_LOCK="${BENCH_LOCK:-${TMPDIR:-/tmp}/webbench.lock}"
export OUT="${OUT:-$BENCH/results.json}"
python3 run.py
python3 report.py "$OUT" > "${OUT%.json}.md"
echo "tables: ${OUT%.json}.md"
