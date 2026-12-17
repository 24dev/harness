#!/usr/bin/env bash
# One-time admin setup for an app repo: factory labels and branch protection for main.
# Usage: protect-repo.sh <owner/repo>. Run by a repo admin with gh logged in.
# Re-running is safe. Requires at least one commit on main.
set -euo pipefail

REPO="${1:-$(gh repo view --json nameWithOwner --jq .nameWithOwner)}"
echo "Configuring $REPO"

label() { gh label create "$1" --color "$2" --description "$3" --repo "$REPO" --force >/dev/null; }
label "spec" "1d76db" "A spec produced by the factory"
label "ready-for-agent" "0e8a16" "Fully specified; an agent can pick it up"
label "ready-for-human" "d93f0b" "Needs a human to implement or decide"
label "needs-triage" "ededed" "Needs evaluation"
label "needs-info" "fef2c0" "Waiting on more information"
label "wontfix" "ffffff" "Will not be actioned"
label "risk:low" "0e8a16" "Claude Review: low merge danger"
label "risk:medium" "fbca04" "Claude Review: medium merge danger"
label "risk:high" "b60205" "Claude Review: high merge danger"
label "factory:needs-human" "d93f0b" "Merge gate waits for a human approval"
label "factory:stuck" "5319e7" "Automated loops gave up; a human needs to look"
label "factory:rework-in-ci" "c5def5" "CI rework workflow may fix this PR"
label "factory" "bfd4f2" "Change to the factory itself"
label "do-not-merge" "000000" "Never auto-merge"

protected=true
gh api -X PUT "repos/$REPO/branches/main/protection" --input - >/dev/null <<'JSON' || protected=false
{
  "required_status_checks": {
    "strict": true,
    "checks": [
      { "context": "gates" },
      { "context": "evals" },
      { "context": "factory / review" },
      { "context": "factory/merge-gate" }
    ]
  },
  "enforce_admins": false,
  "required_pull_request_reviews": null,
  "restrictions": null,
  "required_linear_history": true,
  "allow_force_pushes": false,
  "allow_deletions": false,
  "required_conversation_resolution": false
}
JSON

gh api -X PATCH "repos/$REPO" -F allow_auto_merge=true -F delete_branch_on_merge=true -F allow_squash_merge=true -F allow_merge_commit=false >/dev/null

if [[ "$protected" == "true" ]]; then
  echo "Done. Required checks: gates, evals, factory / review, factory/merge-gate. Human approval is enforced by factory/merge-gate for risky PRs."
else
  echo "Labels created, but $REPO has no branch protection (private repos need GitHub Pro or Team). Checks still run; nothing forces them to pass before a merge." >&2
fi
