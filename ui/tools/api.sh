#!/bin/sh
# Writes ui/API.txt: every public name in the package, one per line, as `module<TAB>signature`.
#
#     sh ui/tools/api.sh            write it
#     sh ui/tools/api.sh --check    fail when it differs from the source
#
# The list comes from `suraes doc`, so it is the compiler's reading of the source, not a grep.
# A change to it is a decision: while the version is 0.x a minor release may break a name with
# notes; from 1.0 a name is deprecated for one minor version before it goes (ui/API.md).
set -eu
cd "$(dirname "$0")/.."
SURAES=${SURAES:-suraes}
OUT=API.txt

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
"$SURAES" doc src -o "$work/docs" >/dev/null

python3 - "$work/docs" > "$work/API.txt" <<'PY'
import html, re, sys, pathlib
docs = pathlib.Path(sys.argv[1])
rows = []
for page in sorted(docs.glob('*.html')):
    if page.name == 'index.html':
        continue
    text = page.read_text()
    for raw in re.findall(r'<pre class="sig"><code>(.*?)</code>', text, re.S):
        sig = html.unescape(re.sub(r'<[^>]+>', '', raw))
        sig = ' '.join(sig.split())
        rows.append(f'{page.stem}\t{sig}')
for row in sorted(rows):
    print(row)
PY

if [ "${1:-}" = "--check" ]; then
    if ! diff -u "$OUT" "$work/API.txt"; then
        echo
        echo "ui/API.txt is out of date: run 'sh ui/tools/api.sh' and review the change."
        echo "A change to a public name is a decision, not an accident (ui/API.md)."
        exit 1
    fi
    echo "ui/API.txt matches the source ($(wc -l < "$OUT" | tr -d ' ') public signatures)"
    exit 0
fi

cp "$work/API.txt" "$OUT"
echo "wrote $OUT ($(wc -l < "$OUT" | tr -d ' ') public signatures)"
