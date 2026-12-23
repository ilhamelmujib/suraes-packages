#!/bin/sh
# Puts a suraes compiler in a new folder and prints the folder of its program:
#
#     sh .ci/install-suraes.sh <folder>
#
# The packages are written against suraes `main`, so CI uses a build of it, named by commit in
# `.ci/compiler.txt` and checked against the SHA-256 written there (a change of compiler is a
# commit that can be read):
#
#     commit <commit of suraes>
#     url https://…/suraes-…-%TARGET%.tar.gz
#     sha256 x86_64-linux <hash>
#     sha256 aarch64-macos <hash>
#
# Without that file it is the latest release, and what needs a newer one is skipped by
# check.sh and examples.sh.
set -eu
cd "$(dirname "$0")/.."
dir=${1:?usage: sh .ci/install-suraes.sh <folder>}
repo=ilhamelmujib/suraes
case "$(uname -s)-$(uname -m)" in
    Darwin-arm64) target=aarch64-macos ;;
    Darwin-x86_64) target=x86_64-macos ;;
    Linux-aarch64 | Linux-arm64) target=aarch64-linux ;;
    Linux-x86_64) target=x86_64-linux ;;
    MINGW*-x86_64 | MSYS*-x86_64) target=x86_64-windows ;;
    *) echo "no suraes for $(uname -s) $(uname -m)" >&2; exit 1 ;;
esac
# (the archive for Windows is a .zip)
ext=tar.gz
[ $target != x86_64-windows ] || ext=zip
mkdir -p "$dir"
dir=$(cd "$dir" && pwd)
if [ -f .ci/compiler.txt ]; then
    url=$(sed -n 's/^url //p' .ci/compiler.txt | sed "s/%TARGET%/$target/; s/\.tar\.gz$/.$ext/")
    sum=$(sed -n "s/^sha256 $target //p" .ci/compiler.txt)
    [ -n "$url" ] && [ -n "$sum" ] || { echo ".ci/compiler.txt has no build for $target" >&2; exit 1; }
    echo "suraes main $(sed -n 's/^commit //p' .ci/compiler.txt)" >&2
else
    base=https://github.com/$repo/releases/latest/download
    curl -fsSL --retry 3 "$base/SHA256SUMS" -o "$dir/SHA256SUMS"
    line=$(grep -- "-$target.$ext$" "$dir/SHA256SUMS")
    sum=${line%% *}
    url=$base/${line##* }
    echo "suraes, the latest release" >&2
fi
curl -fsSL --retry 3 "$url" -o "$dir/suraes.$ext"
if command -v sha256sum >/dev/null; then
    echo "$sum  $dir/suraes.$ext" | sha256sum -c - >&2
else
    echo "$sum  $dir/suraes.$ext" | shasum -a 256 -c - >&2
fi
if [ $ext = zip ]; then
    # (Git for Windows has no unzip; the tar of Windows itself reads .zip)
    "$(cygpath -S)/tar.exe" -xf "$(cygpath -w "$dir/suraes.$ext")" -C "$(cygpath -w "$dir")"
else
    tar xzf "$dir/suraes.$ext" -C "$dir"
fi
for bin in "$dir"/suraes-*/bin; do
    if [ $ext = zip ]; then cygpath -w "$bin"; else echo "$bin"; fi
done
