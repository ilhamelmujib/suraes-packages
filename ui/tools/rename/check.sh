#!/bin/sh
# Runs pascal.py on fixtures/old.txt (an app written the way ui was before 24 December 2026) and
# fails when the result is not fixtures/new.txt; then runs it again, which must change nothing.
set -eu
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/src"
cp fixtures/old.txt "$work/src/main.sur"
python3 pascal.py "$work" >/dev/null
diff -u fixtures/new.txt "$work/src/main.sur"
python3 pascal.py --dry-run "$work" | grep -q '^0 file(s) would change' || { echo "a second run changed the file"; exit 1; }
echo "pascal.py: the fixture is renamed as expected, and a second run changes nothing"
