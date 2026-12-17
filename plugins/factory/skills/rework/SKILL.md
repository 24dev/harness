---
name: rework
description: "Fix a pull request whose CI or Claude Review check failed: read the review findings and failed logs, fix the root causes, re-run the gates and push. Run by .github/workflows/claude-rework.yml when no live agent owns the PR."
argument-hint: "<pr-number> <failed-run-id>"
---

# Factory rework (CI)

The agent that wrote this PR is no longer attached to it, so you take over the CI loop for one round. You are on the PR's head branch.

1. Read the PR body, its spec (`Closes #`, `Part of #`), `CLAUDE.md` and `docs/architecture/COMMANDMENTS.md`.
2. Read what failed:
   - the sticky comment containing `<!-- factory-review -->` and the open inline review comments: `gh pr view <pr> --comments`, `gh api repos/{owner}/{repo}/pulls/<pr>/comments`;
   - the failed logs: `gh run view <failed-run-id> --log-failed`.
3. Fix every blocker and major finding and every failing gate at its root cause, following `${CLAUDE_PLUGIN_ROOT}/agents/software-engineer.md`'s rules: don't edit or skip tests to get green, don't add suppressions, don't widen scope. If a finding is wrong, don't comply with it: reply on its thread explaining why, with the spec or commandment line, and leave it for the next review.
4. Run `make lint typecheck test` until green. If behaviour changed, follow the project's `verify-*` skill for the affected journey.
5. Commit with a message ending in the trailer line `Factory-Rework: <round>`, where round is one more than the number of earlier commits with that trailer on this PR, and push. Don't force-push.
6. Comment on the PR: what you changed per finding, and anything you disputed.

If a finding needs a decision you can't make (architecture, product, a one-way door), don't guess: comment the question, add the `factory:needs-human` label, and stop.
