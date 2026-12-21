#!/bin/sh
# Checks every example project (a folder of examples/ with suraes.toml), or the ones named:
#
#     sh .ci/examples.sh [example…]
#
# For each: the files are formatted, it compiles, its tests pass, and its `smoke.sh` (if
# any) runs it as a user would. An example whose `suraes = ">=…"` is newer than this
# suraes is skipped with a note, not failed: examples may need the next release.
#
# With PG_URL (and psql on PATH) and REDIS_ADDR, `smoke.sh services` also runs against
# PostgreSQL, in a schema of its own (`ex_<example>`, made anew; `public` comes after it in
# the search path, for extensions such as pgvector), and Redis (database 3):
# EXAMPLE_PG_URL and EXAMPLE_REDIS_URL. With NATS_URL (a server with JetStream), the tests
# and smoke runs that use NATS run too. Set SURAES to use a compiler other than `suraes`.
set -eu
cd "$(dirname "$0")/.."
SURAES=${SURAES:-suraes}
export SURAES
ROOT=$PWD

if [ $# -eq 0 ]; then
    set -- $(for d in examples/*/; do [ -f "$d/suraes.toml" ] && printf '%s ' "$(basename "$d")"; done)
fi

# Compiles the example in the current folder; a library (src/lib.sur and no main.sur) is
# checked without a `main`, its tests use it.
check_example() {
    if [ -f src/main.sur ] || [ ! -f src/lib.sur ]; then
        "$SURAES" check
        return
    fi
    o=$("$SURAES" check src/lib.sur 2>&1) && return 0
    case $o in
        *"has no \`fun main()\`"*) return 0 ;;
    esac
    printf '%s\n' "$o"
    return 1
}

failed=0
for ex in "$@"; do
    echo "== examples/$ex"
    dir="$ROOT/examples/$ex"
    [ -f "$dir/README.md" ] || { echo "$ex: README.md is missing"; failed=1; }
    out=$(cd "$dir" && check_example 2>&1) || {
        case $out in
            *"needs suraes"*)
                echo "skip  $ex: $(printf '%s' "$out" | grep -m1 'needs suraes')"
                continue ;;
        esac
        printf '%s\n' "$out"
        echo "FAILED $ex: check"
        failed=1
        continue
    }
    (cd "$dir" && "$SURAES" fmt --check) || failed=1
    (cd "$dir" && "$SURAES" test) || failed=1
    if [ -f "$dir/smoke.sh" ]; then
        sh "$dir/smoke.sh" || { echo "FAILED $ex: smoke"; failed=1; }
        if [ -n "${PG_URL:-}" ] && [ -n "${REDIS_ADDR:-}" ] && command -v psql >/dev/null; then
            schema="ex_$(printf '%s' "$ex" | tr -c 'a-z0-9\n' '_')"
            PGOPTIONS=--client-min-messages=warning psql -q "$PG_URL" -c "drop schema if exists $schema cascade; create schema $schema" >/dev/null
            case $PG_URL in *\?*) sep='&' ;; *) sep='?' ;; esac
            EXAMPLE_PG_URL="$PG_URL${sep}search_path=$schema,public" EXAMPLE_REDIS_URL="redis://$REDIS_ADDR/3" \
                sh "$dir/smoke.sh" services || { echo "FAILED $ex: smoke with services"; failed=1; }
        fi
    fi
done
exit $failed
