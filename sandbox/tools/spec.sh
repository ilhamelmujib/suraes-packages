#!/bin/sh
# Gets the tests of the WebAssembly standard (version 2.0, without vectors) and of its first exceptions, and runs them.
# Needs: git, node, npm, and wasm-tools (github.com/bytecodealliance/wasm-tools) in PATH.
#   sh tools/spec.sh FOLDER
set -e
to=${1:?a folder for the tests}
here=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$to/core" "$to/old" "$to/old-source" "$to/wabt"
to=$(cd "$to" && pwd)
[ -d "$to/spec" ] || git clone -q --depth 1 --branch wg-2.0 https://github.com/WebAssembly/spec "$to/spec"
for f in "$to"/spec/test/core/*.wast; do
    n=$(basename "$f" .wast)
    (cd "$to/core" && wasm-tools json-from-wast "$f" --wasm-dir . -o "$n.json" 2>/dev/null) || echo "not made: $n"
done
for n in rethrow throw try_catch try_delegate; do
    [ -f "$to/old-source/$n.wast" ] || curl -sfLo "$to/old-source/$n.wast" "https://raw.githubusercontent.com/WebAssembly/spec/main/test/legacy/exceptions/core/$n.wast"
done
[ -d "$to/wabt/node_modules" ] || npm install --silent --ignore-scripts --prefix "$to/wabt" wabt
node "$here/tools/legacy.mjs" "$to/wabt" "$to/old-source" "$to/old"
cd "$here"
SANDBOX_SPEC="$to/core" suraes test tests/spec_test.sur
SANDBOX_SPEC="$to/old" suraes test tests/spec_test.sur
