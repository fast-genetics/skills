#!/usr/bin/env bash
# Billed GitHub Actions minutes of one repository in one month, by workflow and runner:
# every job rounded up to a whole minute, times the runner's multiplier (Linux 1, Windows 2,
# macOS 10), as GitHub bills private repositories. Needs `gh` and `jq`, read access to the
# repository, nothing else.
#
#   ci_minutes.sh fast-genetics/susie_fast            # this month
#   ci_minutes.sh fast-genetics/susie_fast 2026-11    # another month
#
# The organisation's total, with every repository, is on GitHub: the organisation's
# Settings, Billing and licensing, Usage (owners only).
set -euo pipefail
repo=${1:?usage: ci_minutes.sh OWNER/REPO [YYYY-MM]}
month=${2:-$(date -u +%Y-%m)}
start="$month-01"
end=$(date -u -d "$start +1 month -1 day" +%Y-%m-%d)   # the range is inclusive

page=1
while :; do
  ids=$(gh api "repos/$repo/actions/runs?per_page=100&page=$page&created=$start..$end" \
        --jq '.workflow_runs[] | "\(.id)\t\(.name)"')
  [ -z "$ids" ] && break
  printf '%s\n' "$ids"
  page=$((page + 1))
done | while IFS=$'\t' read -r id name; do
  jpage=1
  while :; do
    out=$(gh api "repos/$repo/actions/runs/$id/jobs?per_page=100&page=$jpage&filter=all" | jq -r --arg w "$name" '
      .jobs[] | select(.started_at != null and .completed_at != null)
      | ((.completed_at | fromdate) - (.started_at | fromdate)) as $s
      | ((.labels | join(" ")) | if test("macos") then ["macos", 10]
                                 elif test("windows") then ["windows", 2]
                                 else ["linux", 1] end) as $r
      | "\($w)\t\($r[0])\t\((($s + 59) / 60 | floor) * $r[1])"')
    [ -z "$out" ] && break
    printf '%s\n' "$out"
    jpage=$((jpage + 1))
  done
done | awk -F'\t' -v m="$month" -v r="$repo" '
  { k = $1 " / " $2; b[k] += $3; t += $3 }
  END { printf "%s, %s: %d billed minutes\n", r, m, t; for (k in b) printf "  %-40s %6d\n", k, b[k] }'
