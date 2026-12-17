#!/usr/bin/env bash
# Waits for a PR's checks to finish and summarises them, using only the REST API (works in cloud sessions).
# Exit codes: 0 all green · 3 green except a merge gate waiting on a human · 1 something failed · 2 timed out.
set -euo pipefail

pr="${1:?usage: pr-status.sh <pr-number> [timeout-minutes]}"
deadline=$(( $(date +%s) + ${2:-45} * 60 ))

while true; do
  sha="$(gh api "repos/{owner}/{repo}/pulls/$pr" --jq .head.sha)"
  runs="$(gh api --paginate "repos/{owner}/{repo}/commits/$sha/check-runs?per_page=100" \
    --jq '.check_runs[] | [.name, .status, (.conclusion // "-"), .html_url] | @tsv')"
  statuses="$(gh api "repos/{owner}/{repo}/commits/$sha/status" \
    --jq '.statuses[] | [.context, (if .state == "pending" then "in_progress" else "completed" end), .state, .description] | @tsv')"
  all="$(printf '%s\n%s\n' "$runs" "$statuses" | sed '/^$/d')"

  if [[ -n "$all" ]] && ! awk -F'\t' '$2 ~ /^(queued|in_progress|pending|waiting|requested)$/ {found=1} END {exit !found}' <<<"$all"; then
    break
  fi
  if (( $(date +%s) > deadline )); then
    printf '%s\n' "$all"
    echo "Timed out waiting for checks on $sha"
    exit 2
  fi
  sleep 30
done

printf '%s\n' "$all"
failed="$(awk -F'\t' '$3 ~ /^(failure|error|timed_out|cancelled|action_required)$/' <<<"$all")"
if [[ -z "$failed" ]]; then
  echo "ALL GREEN on $sha"
  exit 0
fi
if [[ "$(wc -l <<<"$failed")" -eq 1 ]] && grep -q $'^factory/merge-gate\t.*\tHUMAN:' <<<"$failed"; then
  echo "GREEN, waiting on a human approval (merge danger) on $sha"
  exit 3
fi
echo "FAILED on $sha:"
printf '%s\n' "$failed" | cut -f1,4
exit 1
