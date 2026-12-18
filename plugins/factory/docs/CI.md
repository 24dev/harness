# CI, review and the rework loop

## Checks on every PR

| Check | Workflow | What it does | Blocks merge |
| - | - | - | - |
| `gates` | the app's `ci.yml` | `make setup lint typecheck test` | yes |
| `evals` | the app's `ci.yml` | `make eval`: the regression split of every eval suite, compared to its baseline | yes |
| `factory / review` | `factory-review.yml` → harness `review.yml` | Claude Review: the `harness:review` skill reviews the PR cold against spec, commandments and standards, returns a structured verdict, posts inline findings and a sticky summary, and fails on any blocker or major finding | yes |
| `factory/merge-gate` | set by the review, recomputed by `factory-gate.yml` → harness `gate.yml` | Passes for a passing review of the head commit, unless the change is risky, in which case it waits for a human approval on that commit | yes |

All four are required by branch protection (`plugins/factory/scripts/protect-repo.sh <owner/repo>` (from a harness checkout)). No human review is required by GitHub itself; the merge gate decides when one is needed.

## The verdict

Claude Review returns JSON matching `scripts/review-schema.json` in the plugin:

`verdict` (pass/fail) · `risk` (low/medium/high) · `door` (one-way/two-way) · `blast_radius` · `needs_human` · `summary` · `findings[]` (severity, axis, file, line, issue, fix)

The plugin's `scripts/factory_ci.py` then applies deterministic floors the model can't talk its way past:

- any blocker or major finding forces `fail`;
- a one-way door or `high` risk forces `needs_human`;
- any changed file matching `.github/factory/risk-paths.txt` forces `needs_human`;
- no valid output (crash, timeout, bad JSON) is treated as `fail` + `needs_human`, so the gate fails closed.

It writes the sticky comment, sets `risk:*` and `factory:needs-human` labels, and sets `factory/merge-gate`.

## The rework loop

A failed check goes back to an agent until the PR is green, with three ways to close the loop, in order of preference:

1. **The original agent.** The ticket lead that opened the PR waits on `gh pr checks --watch`, reads the review findings and failed logs, re-runs the stations, and pushes, up to 5 rounds. This is the default, locally and in cloud sessions.
2. **The cloud session's auto-fix or PR Steward.** For a PR opened from a Claude Code cloud session, turn on auto-fix (the CI bar in the session, or `/autofix-pr`) so the same session is woken by CI failures and review comments. On a Team or Enterprise plan, PR Steward (part of Claude Ship) does this for every PR in the repo as the Claude GitHub App. PR Steward and auto-fix are designed not to approve or merge.
3. **The CI rework workflow** (`factory-rework.yml` → harness `rework.yml`, on Sonnet). For a PR labelled `factory:rework-in-ci` that PR Steward isn't watching, a failed `CI` or `Claude Review` run starts a fresh agent with the `factory-rework` skill on the PR branch. Each round is marked with a `Factory-Rework:` commit trailer; after 4 rounds it labels the PR `factory:stuck`.

Ticket leads add `factory:rework-in-ci` when they hit their cap or their session is ending, so overnight work keeps moving after the session stops.

The rework workflow pushes as the Claude GitHub App, so its commits trigger CI again (pushes made with the default `GITHUB_TOKEN` wouldn't). Check the first real rework run end to end: if its push doesn't trigger CI, give the action a GitHub App token instead.

## Auto-merge (on by default)

`factory-automerge.yml` runs when CI or Claude Review finishes. It merges the PR, with `merge_method` (squash by default), only when all of these hold on the PR's latest commit:

- every required check is green: `gates`, `evals`, `factory / review` and `factory/merge-gate` (the `required_checks` input),
- the PR carries a risk label at or below `FACTORY_AUTOMERGE_MAX_RISK` (`low` by default),
- it isn't labelled `factory:needs-human`, `factory:stuck` or `do-not-merge`,
- it targets the default branch (stacked PRs wait for a human), is open, not a draft, and has no merge conflict.

It checks these itself instead of using GitHub's auto-merge, so it works on repos without branch protection (private repos on a free plan). Anything that fails a condition is left for a human, and the run log says which. A risky PR waits for a human approval on the latest commit; a PR opened under the same account can't approve it, so merge those by hand or use `do-not-merge` to hold one back.

Limits: a merge made with the default `GITHUB_TOKEN` doesn't trigger workflows on `main`, so CI doesn't run on the merge commit. Set `FACTORY_AUTOMERGE` to `off` to stop auto-merge. `scripts/test_factory_ci.py` holds the cases that must never merge and runs in `validate.yml`.

## Models and cost

Claude Review runs on Sonnet. A triage step switches it to Opus only when the PR touches a path in `.github/factory/risk-paths.txt` or changes more than 400 lines (`opus_over_lines`). The rework loop runs on Sonnet. Both are inputs on the caller workflows if a repo wants different tiers.

## Settings

| Variable | Default | Meaning |
| - | - | - |
| `FACTORY_MAX_REVIEW_ROUNDS` | 5 | failing reviews before `factory:stuck` |
| `FACTORY_MAX_REWORK_ROUNDS` | 4 | CI rework rounds before `factory:stuck` |
| `FACTORY_AUTOMERGE` | unset (on) | `off` turns auto-merge off |
| `FACTORY_AUTOMERGE_MAX_RISK` | `low` | highest risk label auto-merge accepts |

Secrets: `ANTHROPIC_API_KEY` (recommended for shared CI) or `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`, billed to your subscription). Set one.

## Optional: Claude Ship

On a Team or Enterprise plan you can add Anthropic's managed agents alongside this:

- **Code Review**: a second, managed review with its own `Claude Code Review` check. Its check always completes neutral, so it never blocks; our `review` check stays the gate.
- **PR Steward**: the managed rework loop (option 2 above). Start it in Manual mode and set a spend limit.
- **Claude Approvals**: a policy file (`.claude/approvals.yml`) that decides how many people must approve each path. A starting policy that mirrors our merge gate is in the plugin's `docs/templates/approvals.yml`. Adding the file to `main` turns Approvals on and stops automatic Code Reviews unless a rule lists the `claude/code_review` classifier, so start it in observe mode.

Claude Ship isn't available to organisations with the HIPAA configuration, Zero Data Retention or customer-managed keys. Check this before relying on it for a health product.
