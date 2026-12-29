#!/usr/bin/env bash
# Runs every hour from workflows/watch.yml. Looks for problems and keeps one issue for each kind.
set -euo pipefail
cd "$(dirname "$0")/.."
found=$(mktemp -d)
trap 'rm -rf "$found"' EXIT

# The part of each "- name: what is wrong" line that says WHAT is broken.
names() { sed -n '/^- /s/: .*//p' <<<"$1" | sort; }

# report TITLE FILE INTRO: FILE has one "- name: what is wrong" line per problem. Empty means it's all fine.
# People only get a message when something new breaks or gets fixed, not every hour.
report() {
  local number now before
  number=$(gh issue list --label automatic --state open --limit 100 --json number,title |
    jq -r --arg title "$1" 'map(select(.title == $title)) | .[0].number // empty')
  if [ ! -s "$2" ]; then
    [ -z "$number" ] || gh issue close "$number" --comment "This is fixed, so I'm closing it."
    return
  fi
  now="$3

$(cat "$2")

This is checked every hour, and closes by itself when it's fixed."
  if [ -z "$number" ]; then
    gh label create automatic --description "Opened and closed by the automatic checks" --force
    gh issue create --label automatic --title "$1" --body "$now"
    return
  fi
  before=$(gh issue view "$number" --json body --jq .body | tr -d '\r')
  [ "$before" = "$now" ] || gh issue edit "$number" --body "$now"
  [ "$(names "$before")" = "$(names "$now")" ] ||
    gh issue comment "$number" --body "The list has changed. These have a problem now:

$(cat "$2")"
}

# 1. Tests that failed, were run again on another machine, and failed again.
: > "$found/tests"
for file in test.yml explorer.yml backup.yml build-files.yml; do
  gh run list --workflow "$file" --branch main --limit 20 --json workflowName,conclusion,attempt,url |
    jq -r 'map(select(.conclusion == "success" or .conclusion == "failure")) | .[0] // empty
           | select(.conclusion == "failure" and .attempt > 1) | "- \(.workflowName): failed twice, see \(.url)"' >> "$found/tests"
done
report "An automatic test is failing" "$found/tests" \
  "These tests failed on two different machines, so something really is broken."

# 2. A newer PIVX than the one the scripts install. The checksums need checking by hand.
: > "$found/version"
ours=$(sed -n 's/^VERSION=//p' server-scripts/2-install-node.sh)
newest=$(gh api repos/PIVX-Project/PIVX/releases/latest --jq '.tag_name | ltrimstr("v")') || newest=
if [ -z "$newest" ]; then
  echo "- PIVX Core: the official releases on GitHub can't be found" >> "$found/version"
elif [ "$newest" != "$ours" ]; then
  echo "- PIVX Core: version $newest is out, but the scripts still install $ours" >> "$found/version"
fi
report "The scripts install the wrong version of PIVX" "$found/version" \
  "The version and its checksums are at the top of \`server-scripts/2-install-node.sh\`."

# 3. The public servers. A problem only counts if it's there three times, a minute apart.
for try in 1 2 3; do
  python3 server-scripts/check-servers.py server-scripts/servers.json --list "$found/servers" && break
  [ "$try" = 3 ] || sleep 60
done
[ -e "$found/servers" ] || { echo "the server check itself is broken" >&2; exit 1; }
report "Something PIVX depends on isn't working" "$found/servers" \
  "These failed three checks in a row, seen from GitHub's computers."

# 4. The monthly budget. If this can't be checked, the explorer is down, and part 3 already says so.
if python3 server-scripts/check-budget.py "$found/budget"; then
  report "The monthly budget needs somebody" "$found/budget" \
    "Without it, no proposal gets paid this month. Anybody can do it, and it costs 5 PIV. [How to do it](https://github.com/$GITHUB_REPOSITORY/blob/main/BUDGET-FINALIZATION.md)"
fi
