# Aria Health

Women's health wellness wearable.

This repo is built by a software factory: you describe what you want, an orchestrator plans it with you, and agents build it through a fixed line of stations, with every change passing the same automated brakes before it merges.

## Start here

| I want to… | Do this |
| - | - |
| Set the project up (first time) | `docs/factory/SETUP-CHECKLIST.md`, then `/factory-foundation` in Claude Code |
| Build something | `/factory <what you want>` in Claude Code, a cloud session, or `@Claude` in Slack |
| See how the line works | `docs/factory/PIPELINE.md` |
| Understand CI, review and risk | `docs/factory/CI.md`, `docs/factory/RISK.md` |
| Understand evals and verification | `docs/factory/EVALS.md`, `docs/factory/VERIFICATION.md` |
| Read the rules every PR is held to | `docs/architecture/COMMANDMENTS.md` |

## Layout

```
.claude/agents/       orchestrator, ticket-lead and the station agents
.claude/skills/       factory skills (factory*) and vendored third-party skills
.claude/hooks/        guardrails for every Claude Code session
.github/workflows/    CI gates, Claude Review, merge gate, rework loop, auto-merge (off)
.github/factory/      review verdict schema, paths that always need a human
docs/architecture/    commandments and architecture docs (foundation phase)
docs/adr/             decisions
docs/factory/         how the factory works
evals/                eval suites
scripts/factory/      gate runner, CI helpers, skill sync, branch protection
```
