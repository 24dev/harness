# One-time setup checklist

Things only a human with admin rights can do. Tick them off once per repo.

## GitHub

- [ ] Install the [Claude GitHub App](https://github.com/apps/claude) on the repo (or the org).
- [ ] Add one Actions secret: `ANTHROPIC_API_KEY` (a Claude Console key; best for CI) or `CLAUDE_CODE_OAUTH_TOKEN` (`claude setup-token`; billed to your subscription).
- [ ] Run `scripts/factory/protect-main.sh` with `gh` logged in as an admin: creates labels, requires `gates`, `evals`, `review` and `factory/merge-gate`, turns on auto-merge support and branch deletion.
- [ ] Optional repo variables: `FACTORY_MAX_REVIEW_ROUNDS`, `FACTORY_MAX_REWORK_ROUNDS`, `FACTORY_AUTOMERGE` (leave unset for now), `FACTORY_AUTOMERGE_MAX_RISK`.

## Claude

- [ ] Claude Code on the web: connect GitHub and allow this repo, so cloud sessions and scheduled tasks can run the factory.
- [ ] For cloud sessions you start, turn on auto-fix for the PRs they open (or use PR Steward below).
- [ ] Team/Enterprise, optional: Claude Ship in Organization settings: Code Review, then PR Steward in Manual mode with a spend limit, then Claude Approvals in observe mode (`templates/approvals.yml`). Not available with the HIPAA configuration, ZDR or customer-managed keys.
- [ ] Team/Enterprise: Claude Tag paired with Slack, a factory channel connected to the repo (`SLACK.md`).
- [ ] `claude update` locally, so `/claude-api build-eval` and `/claude-api hillclimb` are current.

## Project

- [ ] Run `/factory-foundation` (attended) and finish its deliverables (`FOUNDATION.md`).
- [ ] Merge the foundation PRs yourself; they all touch risk paths.
- [ ] After the first real requirement, read the retro and the first rework runs end to end, and fix whatever the factory got wrong before opening the throttle.
