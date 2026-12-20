#!/bin/sh
# Builds and runs the three programs, one after the other, and prints the results as
# "implementation alg threads ops_per_second" lines (best of 3 rounds of 2 s each).
#   sh bench/run.sh
# Needs: suraes (SURAES=… to name it), go, cargo. Run it on a quiet machine.
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
(cd suraes && "$SURAES" build >/dev/null && ./build/oauthbench | sed 's/^/suraes /')
(cd go && go build -o gobench . && ./gobench | sed 's/^/go-oidc /')
(cd rust && cargo build --release -q 2>/dev/null && ./target/release/oauthbench | sed 's/^/openidconnect /')
