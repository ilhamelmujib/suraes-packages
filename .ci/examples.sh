#!/bin/sh
# Checks every example project (a folder of examples/ with a suraes.toml, or with several
# packages somewhere inside it), or the ones named:
#
#     sh .ci/examples.sh [example…]
#
# EXCEPT="ide atlas" leaves some out.
#
# For each: the files are formatted, it compiles, its tests pass, and its `smoke.sh` (if
# any) runs it as a user would. An example whose `suraes = ">=…"` is newer than this
# Suraes is skipped with a note, not failed: examples may need the next release.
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

# The folders with a package in the example at $1: itself, or the ones inside it.
packages() {
    if [ -f "$1/suraes.toml" ]; then
        printf '%s\n' "$1"
        return
    fi
    find "$1" -name build -prune -o -name suraes.toml -print | sort | sed 's,/suraes.toml$,,'
}

if [ $# -eq 0 ]; then
    set -- $(for d in examples/*/; do
        case " ${EXCEPT:-} " in (*" $(basename "$d") "*) continue ;; esac
        [ -n "$(packages "$d")" ] && printf '%s ' "$(basename "$d")"
    done)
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

# Checks, formats and tests the package at $1 ($2 names it). 2: it needs a newer Suraes.
check_package() {
    out=$(cd "$1" && check_example 2>&1) || {
        case $out in
            *"needs Suraes"*|*"needs suraes"*)
                echo "skip  $2: $(printf '%s' "$out" | grep -m1 'needs [Ss]uraes')"
                return 2 ;;
        esac
        printf '%s\n' "$out"
        echo "FAILED $2: check"
        return 1
    }
    r=0
    (cd "$1" && "$SURAES" fmt --check) || r=1
    if [ "$(ls "$1"/tests/*_test.sur 2>/dev/null | wc -l)" -gt 12 ]; then
        # each file builds the whole program again: PARTS at a time, or only a part of them (TESTS)
        (cd "$1" && sh "$ROOT/.ci/test-parts.sh") || r=1
    elif [ -d "$1/tests" ] || [ -f "$1/src/main.sur" ]; then
        (cd "$1" && "$SURAES" test) || r=1
    fi
    return $r
}

for ex in "$@"; do
    echo "== examples/$ex"
    dir="$ROOT/examples/$ex"
    [ -f "$dir/README.md" ] || { echo "$ex: README.md is missing"; failed=1; }
    broken=0
    for p in $(packages "$dir"); do
        [ "$p" = "$dir" ] || echo "-- ${p#"$ROOT/"}"
        check_package "$p" "${p#"$ROOT/examples/"}" || { broken=$?; [ $broken = 2 ] || failed=1; }
        # (it needs a newer Suraes: so does the rest)
        [ $broken = 2 ] && break
    done
    [ $broken = 2 ] && continue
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
