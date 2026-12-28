# A `gh` for the review of a pull request: it answers from the files beside it and writes what it was asked to a log; a review
# that is sent is written to sent.json, nothing goes anywhere. Used by review_test.sur.
# sh fake_review.sh DIR SCENARIO ARGS...
d=$1
scenario=$2
shift 2
# (the lists of the GitHub tab are the other script's)
if [ "$1" != api ]; then
  exec sh "$d/fake_gh.sh" "$d" "$scenario" "$@"
fi
echo "$*" >> "$d/log"
f="$d/fake_review"
case "$2" in
  repos/*/pulls/7) cat "$f/pull.json";;
  repos/*/pulls/7/files*) case "$2" in *page=1) cat "$f/files_1.json";; *) echo "[]";; esac;;
  repos/*/compare/*) echo "mergebase1";;
  repos/*/contents/src/table.sur*) case "$2" in *ref=headsha1) cat "$f/new_table.sur";; *ref=mergebase1) cat "$f/old_table.sur";; *) exit 1;; esac;;
  repos/*/contents/README.md*) case "$2" in *ref=headsha1) cat "$f/new_readme.md";; *ref=mergebase1) cat "$f/old_readme.md";; *) exit 1;; esac;;
  graphql) cat "$f/threads.json";;
  repos/*/pulls/7/reviews) if [ "$scenario" = refuse ]; then echo "Validation Failed" >&2; exit 1; fi; cat > "$d/sent.json"; echo '{"id": 99}';;
  *) echo "unexpected: $*" >&2; exit 1;;
esac
