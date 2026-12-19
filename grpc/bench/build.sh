#!/bin/sh
# Builds the three benchmark programs. Needs go, cargo, protoc (with protoc-gen-go and
# protoc-gen-go-grpc on PATH for the Go code, which is committed), and suraes (or SURAES).
set -e
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
(cd suraes && $SURAES build)
(cd go && go build -o bin/bench .)
(cd rust && cargo build --release)
echo "built: suraes/build/bench go/bin/bench rust/target/release/tonic-bench"
