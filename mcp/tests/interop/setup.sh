#!/bin/sh
# Installs the official SDKs the interop tests and the benchmarks use, next to the tests:
#     sh tests/interop/setup.sh
# Needs node (npm) and python3. Then run the interop tests with MCP_INTEROP=1.
set -eu
cd "$(dirname "$0")"
(cd ts2 && npm install --no-audit --no-fund >/dev/null)
(cd ts1 && npm install --no-audit --no-fund >/dev/null)
[ -d py/venv ] || python3 -m venv py/venv
py/venv/bin/pip install -q -r py/requirements.txt
echo "interop SDKs ready"
