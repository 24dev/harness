# Aria Health

Women's health wellness wearable. This repo is run as a **software factory**: the human sets goals and approves risky changes; agents do the work in fixed stations, and every change passes the same brakes before it merges.

## Before any work

1. Read `docs/architecture/COMMANDMENTS.md`. It overrides everything else in this repo except the human. If it still says `STATUS: DRAFT`, the foundation phase hasn't run: stop feature work and run `/factory-foundation` first.
2. Read `GLOSSARY.md` and the ADRs in `docs/adr/` that touch your area. Use glossary terms in code, tests, tickets and PRs.

## How work enters

Any request to build, change or fix product behaviour, from the terminal, a cloud session or Slack (`@Claude`), goes through the factory skill: `/factory <requirement>`. Don't freelance a feature outside it. Tiny chores (typo, dependency bump, docs) may skip planning but still go through a PR and CI.

The pipeline, stations and loop limits are in `docs/factory/PIPELINE.md`.

## Non-negotiables

- Every change lands by pull request. Never push to `main`, never force-push, never merge a PR yourself.
- `make lint typecheck test` must pass locally before you push. Don't weaken, skip or delete a test or a lint rule to get green; fix the code or escalate.
- Tests are written before implementation (red, then green). Test behaviour through public interfaces, not internals.
- Prove behaviour at runtime, not just in tests: use the project's `verify-*` skill and attach the evidence to the PR.
- Minimal comments. Code explains itself through names, types and structure. A comment is allowed only for non-obvious behaviour forced by something outside our control (a vendor, protocol, platform or regulation), a public API contract, or a link to an issue/RFC. Run `/no-comments` on your diff before review.
- Never read, print or commit secrets, `.env*` files, or real user health data. Use synthetic fixtures.
- PR bodies use the `pr` skill shape: Summary, Evidence, Merge Danger (door type + blast radius).

## Commands

All gates go through the Makefile so CI and agents run the same thing:

`make setup` · `make lint` · `make typecheck` · `make test` · `make eval` · `make verify` · `make ci` (everything CI runs)

## GitHub from cloud sessions

Claude Code cloud sessions (web, mobile, scheduled, Slack) can't use GitHub's GraphQL API, so `gh pr create`, `gh pr checks`, `gh pr view --json` and `gh issue view --json` fail there. Use REST everywhere so the same steps work on every runner:

- Open a PR: `gh api repos/{owner}/{repo}/pulls -f title='…' -f head=<branch> -f base=<base> -F body=@<file>`
- Read a PR / issue: `gh api repos/{owner}/{repo}/pulls/<n>`, `gh api repos/{owner}/{repo}/issues/<n>`, and `…/issues/<n>/comments`
- Wait for and summarise checks: `scripts/factory/pr-status.sh <pr>` (exit 0 green, 3 waiting on a human, 1 failed)
- Labels: `gh api repos/{owner}/{repo}/issues/<n>/labels -f 'labels[]=<label>'`
- Failed job logs: `gh api repos/{owner}/{repo}/actions/jobs/<job-id>/logs`

## Agent skills

### Issue tracker

GitHub Issues on this repo, via `gh`. See `docs/agents/issue-tracker.md`.

### Triage labels

Default five roles (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` + `docs/adr/`. See `docs/agents/domain.md`.

### Vendored skills

Third-party skills under `.claude/skills/` are pinned copies (see `docs/factory/VENDORED.md`). Don't edit them in place; change the factory's own skills (`factory*`) or re-sync with `scripts/factory/sync-skills.sh`. Skills marked user-invoked can still be followed by reading their `SKILL.md` directly when the factory skill tells you to.
