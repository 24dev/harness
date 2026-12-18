# Factory rules

This repo runs as a software factory. The human sets goals and approves risky changes; agents do the work in fixed stations; every change passes the same brakes before it merges. Full design: `${CLAUDE_PLUGIN_ROOT}/docs/PIPELINE.md`.

## Before any work

1. Read `docs/architecture/COMMANDMENTS.md`. It overrides everything except the human. If it says `STATUS: DRAFT`, follow its default rules and carry on; `/harness:foundation` is optional and only runs when the human asks.
2. Read `GLOSSARY.md` and the ADRs in `docs/adr/` that touch your area. Use glossary terms in code, tests, tickets and PRs.

## How work enters

Any request to build, change or fix product behaviour, from a terminal, a cloud session or Slack, goes through `/harness:start <requirement>`. It gets on with the work: it interviews and plans only when the human asks for a plan. Tiny chores (typo, dependency bump, docs) still go through a PR and CI.

## Non-negotiables

- Every change lands by pull request. Never push to `main`, force-push, or merge a PR yourself: the Factory Auto Merge workflow merges low-risk PRs once every check is green.
- `make lint typecheck test` passes before you push. Never weaken, skip or delete a test, lint rule or type to get green.
- Tests first (red, then green), through public interfaces.
- Prove behaviour at runtime with the project's `verify-*` skill and attach the evidence to the PR.
- Minimal comments: only for constraints imposed from outside our code (vendor, protocol, platform, regulation), public API contracts, or issue/RFC links. Run `/harness:no-comments` on your diff before review.
- Never read, print or commit secrets, `.env*` files or real user data. Synthetic fixtures only.
- PR bodies follow the `pr` skill: Summary, Evidence, Merge Danger (door type + blast radius).

## Spend tokens where they matter

Opus plans (orchestrator, architect, formal verification, evals). Sonnet builds and reviews. Haiku does chores. Don't start an Opus agent for work a Sonnet station covers, and keep prompts to subagents as pointers, not pasted content.

## GitHub from cloud sessions

Cloud sessions (web, mobile, scheduled, Slack) can't use GitHub GraphQL, so `gh pr create`, `gh pr checks` and `gh pr/issue view --json` fail there. Use REST everywhere:

- Open a PR: `gh api repos/{owner}/{repo}/pulls -f title='…' -f head=<branch> -f base=<base> -F body=@<file>`
- Read: `gh api repos/{owner}/{repo}/pulls/<n>`, `…/issues/<n>`, `…/issues/<n>/comments`
- Wait for checks: `${CLAUDE_PLUGIN_ROOT}/scripts/pr-status.sh <pr>` (exit 0 green, 3 waiting on a human, 1 failed)
- Labels: `gh api repos/{owner}/{repo}/issues/<n>/labels -f 'labels[]=<label>'`
- Failed job logs: `gh api repos/{owner}/{repo}/actions/jobs/<job-id>/logs`

## Repo conventions the skills expect

- Issue tracker: GitHub Issues (`docs/agents/issue-tracker.md`); triage labels in `docs/agents/triage-labels.md`; domain docs in `docs/agents/domain.md`.
- Gates: `make setup lint typecheck test eval verify`.
- Paths that always need a human: `.github/factory/risk-paths.txt`.
