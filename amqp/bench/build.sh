#!/bin/sh
# Builds every benchmark client: Go, Rust (release), the Python venv and node_modules,
# and the Suraes client when Suraes is available. Needs go, cargo, python3, node + npm.
set -e
cd "$(dirname "$0")"
(cd go && go build -o bin/bench .)
(cd rust && cargo build --release)
[ -d python/.venv ] || python3 -m venv python/.venv
python/.venv/bin/pip install -q -r python/requirements.txt
(cd node && npm install --silent)
if command -v "${SURAES:-suraes}" >/dev/null 2>&1 && [ -d suraes ]; then
  (cd suraes && "${SURAES:-suraes}" build)
else
  echo "Suraes client not built (no Suraes or no suraes/ directory); run.py will skip it"
fi
echo "built: go/bin/bench rust/target/release/{amqprs,lapin} python/.venv node/node_modules"
