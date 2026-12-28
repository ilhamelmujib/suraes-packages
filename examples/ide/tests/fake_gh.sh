# A `gh` that answers from the files beside it, and writes what it was asked to a log. Used by hub_test.sur.
# sh fake_gh.sh DIR SCENARIO ARGS...
d=$1
scenario=$2
shift 2
echo "$*" >> "$d/log"
if [ "$scenario" = signedout ]; then
  echo "To get started with GitHub CLI, please run:  gh auth login" >&2
  exit 4
fi
f="$d/fake_gh"
case "$1 $2" in
  "pr list") cat "$f/pr_list.json";;
  "pr view") cat "$f/pr_view.json";;
  "pr diff") cat "$f/pr_diff.txt";;
  "pr checkout") echo "Switched to branch faster-tables";;
  "issue list") cat "$f/issue_list.json";;
  "issue view") cat "$f/issue_view.json";;
  "run list") case "$*" in *--branch*) cat "$f/run_latest.json";; *) cat "$f/run_list.json";; esac;;
  "run view") case "$*" in *--log-failed*) cat "$f/run_log.txt";; *) cat "$f/run_jobs.json";; esac;;
  *) echo "unexpected: $*" >&2; exit 1;;
esac
