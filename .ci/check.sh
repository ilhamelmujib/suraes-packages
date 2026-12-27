#!/bin/sh
# Checks every official package (a folder with suraes.toml), or the ones named:
#
#     sh .ci/check.sh [package…]
#
# For each: the files are formatted (`suraes fmt --check`), the tests pass
# (`suraes test`; tests that need a server read its address from the environment, as
# REDIS_ADDR and PG_URL), the README starts with its `suraes add` line, and every example builds
# from a new project that adds the package (as a user would).
# A package whose `suraes = ">=…"` is newer than this Suraes is skipped with a note, not failed.
#
# SHARD=2/3 checks the second of three parts of the packages; EXCEPT="ui web" leaves some out.
# LIMIT is the seconds a package's tests may take (default 900, where there is `timeout`).
# Set SURAES to use a compiler other than the `suraes` on PATH.
set -eu
cd "$(dirname "$0")/.."
SURAES=${SURAES:-suraes}
ROOT=$PWD
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

if [ $# -eq 0 ]; then
    set -- $(for d in */; do [ -f "$d/suraes.toml" ] && printf '%s ' "${d%/}"; done)
fi

if [ -n "${SHARD:-}" ]; then
    i=0
    part=
    for pkg in "$@"; do
        case " ${EXCEPT:-} " in *" $pkg "*) continue ;; esac
        [ $((i % ${SHARD#*/} + 1)) -ne "${SHARD%/*}" ] || part="$part $pkg"
        i=$((i + 1))
    done
    # shellcheck disable=SC2086
    set -- $part
fi

# A test that waits for ever fails instead of holding the job for hours.
limited() {
    if command -v timeout >/dev/null; then
        timeout -k 10 "${LIMIT:-900}" "$@" || {
            r=$?
            [ $r -ne 124 ] || echo "stopped after ${LIMIT:-900} s: a test does not end"
            return $r
        }
    else
        "$@"
    fi
}

failed=0
for pkg in "$@"; do
    echo "== $pkg"
    dir="$ROOT/$pkg"
    for f in suraes.toml src/lib.sur README.md CHANGELOG.md; do
        [ -f "$dir/$f" ] || { echo "$pkg: $f is missing"; failed=1; }
    done
    grep -q "^name = \"$pkg\"" "$dir/suraes.toml" || { echo "$pkg: [package] name is not \"$pkg\""; failed=1; }
    # the Suraes versions it was checked with: `>=0.4, <0.5`; only `>=0.3` may leave out
    # the bound, since Suraes 0.3 cannot read one
    if ! grep -q '^suraes = ">=[0-9.]*, <[0-9.]*"$' "$dir/suraes.toml" &&
        ! grep -q '^suraes = ">=0\.3"$' "$dir/suraes.toml"; then
        echo "$pkg: suraes.toml must say which Suraes versions it was checked with (suraes = \">=0.4, <0.5\")"
        failed=1
    fi
    if grep -q '^suraes = ">=0\.3[.0-9]*, ' "$dir/suraes.toml"; then
        echo "$pkg: Suraes 0.3 cannot read \`<\` in suraes = \"…\": write \">=0.3\", or \">=0.4, <0.5\""
        failed=1
    fi
    grep -q "suraes add $pkg " "$dir/README.md" || { echo "$pkg: README.md has no \`suraes add $pkg …\` line"; failed=1; }
    newer=$(cd "$dir" && "$SURAES" check src/lib.sur 2>&1 | grep -m1 "needs [Ss]uraes") || true
    if [ -n "$newer" ]; then
        echo "skip  $pkg: ${newer#error: }"
        continue
    fi
    (cd "$dir" && "$SURAES" fmt --check) || failed=1
    if [ "$pkg" = ui ]; then
        (cd "$dir" && SURAES="$SURAES" limited sh "$ROOT/.ci/test-parts.sh") || failed=1
    else
        (cd "$dir" && limited "$SURAES" test) || failed=1
    fi
    for ex in "$dir"/examples/*.sur; do
        [ -f "$ex" ] || continue
        name=$(basename "$ex" .sur)
        # (a project name has no `-`)
        new=$(printf '%s' "${pkg}_$name" | tr - _)
        proj="$WORK/$new"
        (cd "$WORK" && "$SURAES" new "$new" >/dev/null) &&
            rm -f "$proj/src/greet.sur" "$proj/tests/greet_test.sur" &&
            cp "$ex" "$proj/src/main.sur" &&
            (cd "$proj" && "$SURAES" add "$pkg" --path "$dir" >/dev/null && "$SURAES" build >/dev/null) &&
            echo "ok    example $name builds" || { echo "FAILED example $name"; failed=1; }
    done
done
exit $failed
