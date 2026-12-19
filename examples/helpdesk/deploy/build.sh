#!/bin/sh
# Makes the Linux object files the image links (deploy/Dockerfile): suraes compiles for
# Linux on any machine, and the image's first stage links them with its C compiler.
#
#     sh deploy/build.sh            # for the CPU of the Docker host
#     sh deploy/build.sh x86_64     # or aarch64
#
# When suraes ships for Linux, the image can compile in a stage of its own instead.
set -eu
cd "$(dirname "$0")/.."
SURAES=${SURAES:-suraes}
arch=${1:-$(docker version -f '{{.Server.Arch}}' 2>/dev/null || uname -m)}
case $arch in
    arm64 | aarch64) arch=aarch64 ;;
    amd64 | x86_64) arch=x86_64 ;;
    *) echo "unknown CPU $arch: aarch64 or x86_64" >&2; exit 1 ;;
esac
mkdir -p build/linux
"$SURAES" build --target "$arch-linux" --emit=obj -o build/linux/helpdesk.o
"$SURAES" runtime --target "$arch-linux" -o build/linux/rt.o
echo "build/linux: helpdesk.o and rt.o for $arch-linux"
