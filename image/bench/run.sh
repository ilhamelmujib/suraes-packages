#!/bin/sh
# Builds every client and runs every workload on the images made by data.py.
#
#     python3 data.py data && sh run.sh
#
# Each run is a process of its own (best of several runs inside); the process's peak
# memory and CPU time come from time(1). Each takes a lock (BENCH_LOCK, a folder made
# with mkdir) so that two benchmarks on one machine never overlap. Output: results.txt,
# one line per client, workload and round: client workload ms cpu_ms rss_mb wall_ms.
set -eu
cd "$(dirname "$0")"
SURAES=${SURAES:-suraes}
export IMG_DATA=${IMG_DATA:-$PWD/data}
LOCK=${BENCH_LOCK:-${TMPDIR:-/tmp}/imagebench.lock}
OUT=${OUT:-results.txt}
ROUNDS=${ROUNDS:-3}
PY=${PYTHON:-python3}

[ -f "$IMG_DATA/photo1080.png" ] || { echo "no images in $IMG_DATA: python3 data.py $IMG_DATA"; exit 1; }

if [ -z "${SKIP_BUILD:-}" ]; then
    (cd suraes && "$SURAES" build)
    (cd go && go build -o imagebench-go .)
    (cd rust && cargo build --release)
    sh c/fetch.sh
    cc -O3 -o c/imagebench-c c/main.c -lm
    (cd node && npm install --silent)
fi

WORKLOADS="startup png_decode_photo1080 png_decode_photo4k png_decode_screen1080 png_decode_screen4k jpeg_decode_photo1080 jpeg_decode_photo4k jpeg_decode_photo1080_444 jpeg_decode_screen1080 png_encode_photo1080 png_encode_photo4k png_encode_screen1080 jpeg_encode_photo1080 jpeg_encode_photo4k resize_4k_thumb totensor_224"

while ! mkdir "$LOCK" 2>/dev/null; do
    echo "waiting for $LOCK"
    sleep 5
done
trap 'rmdir "$LOCK"' EXIT INT TERM

: > "$OUT"
for client in suraes rust-image rust-zune go c-stb pillow sharp; do
    for w in $WORKLOADS; do
        r=1
        while [ $r -le "$ROUNDS" ]; do
            case $client in
                suraes) cmd="suraes/build/imagebench" ;;
                rust-image) cmd="rust/target/release/imagebench image" ;;
                rust-zune) cmd="rust/target/release/imagebench zune" ;;
                go) cmd="go/imagebench-go" ;;
                c-stb) cmd="c/imagebench-c" ;;
                pillow) cmd="$PY python/main.py" ;;
                sharp) cmd="node node/main.js" ;;
            esac
            /usr/bin/time -l env ONLY=$w $cmd > run.out 2> run.err || true
            ms=$(awk -v w="$w" '$1==w {print $2}' run.out | head -1)
            if [ -n "$ms" ]; then
                cpu=$(awk '/ real / && / user / {print int(($3 + $5) * 1000)}' run.err | head -1)
                rss=$(awk '/maximum resident set size/ {print int($1/1048576)}' run.err | head -1)
                wall=$(awk '/ real / && / user / {print int($1 * 1000)}' run.err | head -1)
                echo "$client $w $ms ${cpu:-0} ${rss:-0} ${wall:-0}" >> "$OUT"
            fi
            r=$((r + 1))
        done
    done
done
rm -f run.out run.err
echo "wrote $OUT"
