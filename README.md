# Harness

A software factory for any repo: an agent harness that behaves the same way every time, runs live on your machine or in the cloud overnight, works several requirements in parallel with several agents on each, and gates every change hard enough that a human only looks at the risky ones.

You run the factory; agents are the workers. A requirement becomes a short spec and tickets (planned with you only if you ask), then each ticket goes down a fixed production line of stations. Every PR then passes the same brakes: deterministic gates, an automated Claude Review with a merge-danger call, and a merge gate that holds risky changes for a human.

The harness ships as a Claude Code **plugin** (`harness`) plus **reusable GitHub workflows**. App repos install it; they don't copy it.

**One command does the work:** `/harness:start <requirement>` takes a requirement through planning, build, PR and review to completion. The other `/harness:` commands are secondary helpers it uses or that you rarely need, and may be removed later.

## Contents

1. [How it's packaged](#how-its-packaged)
2. [The production line](#the-production-line)
3. [Setting up a repo](#setting-up-a-repo)
4. [Foundation phase](#foundation-phase-the-ten-commandments)
5. [Daily workflow](#daily-workflow)
6. [CI: review, merge danger, rework](#ci-review-merge-danger-and-the-rework-loop)
7. [Models and token spend](#models-and-token-spend)
8. [Evals](#evals)
9. [Verification](#verification-runtime-ui-properties-formal)
10. [Code standards and guardrails](#code-standards-and-guardrails)
11. [Trust ramp and known limits](#trust-ramp-and-known-limits)
12. [Working on the harness](#working-on-the-harness)
13. [Sources](#sources)

## How it's packaged

```
24dev/harness (this repo, public)
├── .claude-plugin/marketplace.json     marketplace "harness" with one plugin
├── plugins/factory/                    the plugin
│   ├── RULES.md                        factory rules, loaded into every session by a hook
│   ├── agents/                         orchestrator, ticket-lead, stations, architect, eval-engineer…
│   ├── skills/                         run, foundation, init, review, rework + vendored skills
│   ├── hooks/                          guard (blocks force-push, push to main, merging…), session start
│   ├── scripts/                        CI verdict/merge-gate logic, PR status, repo protection
│   ├── template/                       what /harness:init copies into an app repo
│   └── docs/                           pipeline, CI, risk, evals, verification, Slack, foundation
├── .github/workflows/                  reusable: review.yml, gate.yml, rework.yml, auto-merge.yml
└── scripts/sync-skills.sh              re-vendors third-party skills at pinned commits
```

An app repo carries only what is specific to it:

| File | Why it's per-repo |
| - | - |
| `CLAUDE.md` | project name, stack, run commands |
| `.claude/settings.json` | enables `harness@harness`, project permissions |
| `Makefile`, `scripts/gate.sh` | the gate contract: `setup lint typecheck test eval verify` |
| `.github/workflows/ci.yml` | runs the gates |
| `.github/workflows/factory-*.yml` | four ~15-line callers of the harness's reusable workflows, pinned by `@ref` |
| `.github/factory/risk-paths.txt`, `setup-toolchain.sh` | what always needs a human; how CI installs the stack |
| `docs/architecture/`, `docs/adr/`, `GLOSSARY.md` | the project's commandments, decisions and terms |
| `evals/`, `.claude/skills/verify-<app>/` | the project's eval suites and generated runtime-verification skill |

Skills are namespaced under the plugin: `/harness:start`, `/harness:foundation`, `/harness:init`, `/harness:grill-me` and so on. Agents are `harness:ticket-lead`, `harness:qa`, etc.

## The production line

```mermaid
flowchart TD
    R[Requirement<br/>terminal · cloud · Slack · issue] --> O{{Orchestrator<br/>/harness:start}}
    O --> G[Grill] --> S[Spec issue] --> T[Tickets as sub-issues<br/>blocking edges]
    T --> P{Plan gate}
    P -->|frontier| L[Ticket lead × N<br/>own worktree, max 4]
    subgraph Line[Station line, one per ticket]
      TE[1 Test engineer<br/>red tests] --> SWE[2 Software engineer<br/>green, lint, types]
      SWE --> QA[3 QA<br/>verify skill · Bombadil]
      QA --> QC[4 QC judge<br/>if AI output]
      QC --> FV[5 Formal verifier<br/>if invariant]
      FV --> SR[6 Standards & spec review]
      SR -->|fail, max 3| SWE
    end
    L --> TE
    SR -->|pass| PR[PR with Merge Danger]
    PR --> CI[CI: gates · evals · Claude Review · merge gate]
    CI -->|fail, max 5| L
    CI -->|green, low risk| M[Merge]
    CI -->|green, risky| H[Human approval] --> M
```

| Station | Agent | Runs | Model | Edits code |
| - | - | - | - | - |
| Orchestrator | main session with `/harness:start`, or `claude --agent harness:orchestrator` | every requirement | Opus | no |
| Ticket lead | `harness:ticket-lead` (own worktree) | one per frontier ticket | Sonnet | no, coordinates |
| 1 Test engineer | `harness:test-engineer` | always | Sonnet | tests only |
| 2 Software engineer | `harness:software-engineer` | always, and every rework | Sonnet | yes, never the tests |
| 3 QA | `harness:qa` | always | Sonnet | no |
| 4 QC judge | `harness:qc-judge` | model-generated output | Sonnet | no |
| 5 Formal verifier | `harness:formal-verifier` | a named invariant | Opus | its model only |
| 6 Standards & spec review | `harness:spec-reviewer` + `harness:comment-sicko` | always | Sonnet + Haiku | no |
| Architect | `harness:architect` | foundation, or an undecided architecture call | Opus | docs only |
| Eval engineer | `harness:eval-engineer` | new AI behaviour, saturated suites, hillclimbs | Opus | evals, prompts |

Stations talk through pointers (issue numbers, file paths, SHAs), never pasted content, so each agent starts fresh and stays in the smart zone. Subagents can start their own subagents up to three levels deep, which is what lets orchestrator → ticket lead → station work without filling the orchestrator's context.

**Loop caps** (each hands to a human at the cap): station rework 3 · ticket lead's CI loop 5 · CI rework workflow 4 · failing Claude Reviews 5 · parallel ticket leads 4.

**Where a human re-enters:** grilling and the plan gate (only when you ask for a plan), one-way-door tickets labelled `ready-for-human` (unattended), the merge gate on risky PRs, anything labelled `factory:stuck`, and every change to the factory's own files.

## Setting up a repo

1. **You:** create the repo with a first commit on `main`.
2. **You, once:** install the plugin on each surface you use.
   - **Cloud sessions, Claude Tag, scheduled tasks:** add the marketplace `24dev/harness` and the `harness` plugin at [claude.ai/customize/plugins](https://claude.ai/customize/plugins). Cloud sessions load only account plugins and ignore marketplaces declared in a repo's settings.
   - **Terminal and desktop app:** `/plugin install harness --marketplace 24dev/harness`, then `/reload-plugins`.
3. In the repo: `/harness:init <name> <one-line description>`. It opens a PR with the template above. It never overwrites existing files, only merges into them.
4. **You:** enable GitHub Actions, install the [Claude GitHub App](https://github.com/apps/claude), add one Actions secret: `ANTHROPIC_API_KEY` (best for CI) or `CLAUDE_CODE_OAUTH_TOKEN` (`claude setup-token`).
5. **You:** merge the init PR (its own review fails closed until the secret exists).
6. **You:** `plugins/factory/scripts/protect-repo.sh <owner/repo>` from a harness checkout: labels, and required checks `gates`, `evals`, `factory / review`, `factory/merge-gate`.
7. **You:** Claude Code on the web: connect GitHub and allow the repo, so cloud and overnight runs work.
8. Optional on Team/Enterprise: Claude Ship (Code Review, PR Steward, Claude Approvals) and Claude Tag in Slack.
9. Run `/harness:foundation`, attended.

Details: `plugins/factory/docs/SETUP-CHECKLIST.md`.

## Foundation phase: the ten commandments

`/harness:foundation` is optional: feature work follows the draft defaults until you run it. It's attended, because most of its decisions are one-way doors.

1. **Grill on the product**: users and claims, surfaces, data and consent, any AI output, team and runtime constraints. Terms land in `GLOSSARY.md`.
2. **The architect drafts** `SYSTEM.md`, `API.md`, `DATA.md`, `SECURITY-PRIVACY.md`, `QUALITY.md` and ADRs, and lists every one-way door as a question with a recommended answer. You decide those.
3. **Settle the commandments**: ten rules in `docs/architecture/COMMANDMENTS.md`, each checkable against a diff, each with its reason and the tool that enforces it. Claude Review fails any PR that breaks one; they change only by ADR.
4. **Wire the gates** as tickets through the normal line: strict lint and types, architecture-boundary checks, the verify skill, evals (or an ADR saying none are needed), and a formal check if grilling found a costly ordering or concurrency property.

Default commandments (the draft the foundation sharpens): domain modules as boundaries · contracts first · designed, forward-only migrations · personal data minimised and protected · illegal states unrepresentable · tests describe behaviour · idempotent, retry-safe operations · fail loudly with observability · prove it runs · code speaks, comments are rare.

Lint, types and tests are mandatory everywhere. An unconfigured gate passes only while the repo has no application code; the first app file makes it fail CI.

## Daily workflow

Every requirement goes through `/harness:start <requirement>`. **Attended** (you're answering) it asks; **unattended** (overnight, Slack "I'll check back", no reply) it never blocks: it writes assumptions into the spec and holds one-way doors as `ready-for-human`.

1. **Grill** with Matt Pocock's `grilling` / `grill-with-docs` / `domain-modeling`: one question at a time, recommended answer first, code explored before asking.
2. **Spec** (`to-spec`): a GitHub issue with acceptance criteria, journeys QA must drive, the eval rubric if output is AI-generated, any formal property, assumptions, merge-danger forecast.
3. **Tickets** (`to-tickets`): tracer-bullet vertical slices as sub-issues with native blocking edges, each sized for one fresh context (roughly one or two modules, under ~400 changed lines) and listing its conditional stations.
4. **Plan gate**: only when you asked for a plan; otherwise the line starts straight away.
5. **Run the frontier**: one ticket lead per unblocked ticket, up to 4 in parallel. Dependent tickets stack on their blocker's branch.
6. **Hand back**: a summary on the spec and in chat or Slack (PRs, merge danger, what waits on you, merge order), then `retro` proposes factory improvements as a separate PR.

Many of Matt Pocock's and pstack's skills can only be started by a human typing them, so the factory skills read their `SKILL.md` files directly from the plugin. You can still type `/harness:grill-me` and friends yourself.

| Mode | Start | Notes |
| - | - | - |
| Live on your machine | `/harness:start …` or `claude --agent harness:orchestrator` | attended; local worktrees |
| Cloud | Claude Code on the web or mobile | survives closing the laptop; turn on auto-fix for its PRs |
| Overnight | scheduled cloud task: `/harness:start #<issue>` | unattended; PRs labelled for the CI rework loop before it stops |
| Slack | `@Claude /harness:start …` (Claude Tag, Team/Enterprise) | attended if you stay in the thread |
| Parallel requirements | one session per requirement | each orchestrator owns its spec and branches |

Cloud sessions can't use GitHub GraphQL, so `gh pr create`, `gh pr checks` and `gh pr view --json` fail there. Every agent instruction uses REST, and `scripts/pr-status.sh` waits on checks.

## CI: review, merge danger and the rework loop

| Required check | Source | What it does |
| - | - | - |
| `gates` | app `ci.yml` | `make setup lint typecheck test` |
| `evals` | app `ci.yml` | `make eval`: regression split of every suite against its baseline |
| `factory / review` | `factory-review.yml` → `review.yml` | Claude Review against spec, commandments and standards; inline findings, sticky summary; fails on any blocker or major finding |
| `factory/merge-gate` | review, recomputed by `gate.yml` | passes on a passing review of the head commit, unless the change is risky, then waits for a human approval on that commit |

**The verdict** is structured JSON (`claude-code-action` with `--json-schema`): verdict, risk, door, blast radius, needs-human, summary, findings. `factory_ci.py` applies floors the model can't argue past: any blocker or major finding fails; a one-way door or high risk needs a human; any file matching `risk-paths.txt` needs a human; no valid output fails and needs a human, so the gate fails closed. Bot approvals and approvals of older commits don't release the gate.

**Merge danger** follows Matt Pocock's `pr` skill: a door type and a one-word blast radius. One-way doors include destructive migrations, published contract breaks, changes to how personal data is stored, shared or consented, auth, infra, CI and the factory itself.

**The rework loop**, in order of preference:

1. **The original agent.** The ticket lead waits on checks, reads findings and failed logs, re-runs the stations and pushes, up to 5 rounds.
2. **Auto-fix or PR Steward.** A cloud session's auto-fix wakes that same session on failures and review comments; on Team/Enterprise, PR Steward does it for every PR. Neither approves nor merges.
3. **CI rework** (`rework.yml`). PRs labelled `factory:rework-in-ci` and not watched by PR Steward get a fresh Sonnet agent with `/harness:rework`, up to 4 rounds, then `factory:stuck`.

**Auto-merge** is on by default. When `gates`, `evals`, `factory / review` and `factory/merge-gate` are all green on the latest commit, the PR is labelled `risk:low` (or `risk:medium` if `FACTORY_AUTOMERGE_MAX_RISK` allows it) and carries no `factory:needs-human`, `factory:stuck` or `do-not-merge` label, the workflow merges it. It checks those conditions itself, so it works without branch protection or GitHub's auto-merge setting. Set the repo variable `FACTORY_AUTOMERGE` to `off` to stop it.

## Models and token spend

Opus where a mistake is expensive and the work is rare; Sonnet for the modular work that runs on every ticket; Haiku for chores.

| Opus | Sonnet | Haiku |
| - | - | - |
| orchestrator planning, architect, formal verifier, eval engineer | ticket lead, test engineer, software engineer, QA, QC judge, spec reviewer, CI review (default), CI rework | comment-sicko, chores (docs, dependency bumps, labels) |

- CI review triages each PR: Opus only when it touches a risk path or changes more than 400 lines.
- Run the main session with `/model opusplan` to plan on Opus and execute on Sonnet.
- Agents receive pointers, not pasted files, and stations start fresh, which keeps contexts short.
- Every agent loop is capped, so a stuck ticket can't burn tokens indefinitely.

## Evals

How strict depends on the product. User-facing model output gets an eval suite per feature and a strict QC judge on every PR that touches it. Models used internally get suites with programmatic graders where the output is constrained. No model in the product: an ADR says so, and tests, runtime verification and formal checks carry it. Policy follows [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents).

**Every suite:** cases mirror production (de-identified transcripts, then bug reports, then five to ten hand-written cases, then synthesised ones) · both sides tested (should and shouldn't) · unambiguous cases with reference answers · the cheapest grader that fits, LLM judges with checkable-claim rubrics, an "unknown" option, never the model under test · graders validated before trusting them · baselines with repeats and confidence intervals · capability suites start low, regression suites gate PRs · pass^k for user-facing · transcripts read every time.

**QC judge:** defaults to fail. Typical hard fails for a health or advice product: advice beyond approved scope, missing escalation, invented facts, cross-user leakage, alarming language. A drop larger than measured noise fails.

**Hillclimbing** with `/claude-api build-eval` and `/claude-api hillclimb` (inside Claude Code; `claude update`), per [Automating eval design and hillclimbing with Claude](https://claude.dev/blog/automating-eval-design-and-hillclimbing/):

1. One goal per climb; a floor for every other metric (baseline minus noise).
2. Random train/test split, recorded once; the climber reads only train transcripts.
3. Check noise first; if it's bigger than the smallest improvement worth having, add repeats or cases.
4. One root-cause change per round on a cheap, attributable surface (prompt, skill, tool descriptions, model, effort).
5. Keep a change only if train and test both improve beyond noise; revert if only train improves.
6. After two or three flat rounds, stop editing and sort remaining failures by cause.
7. Finish on the best test score with confidence intervals; a gain within noise doesn't merge.

**The five problems from the ClaudeDevs video (15 Dec 2026):**

| Problem | Fix |
| - | - |
| Vague check ("thorough and helpful" rewards length) | read the replies; write a check that states what you want |
| Made-up inputs (cases written from the FAQ) | real production inputs with personal details removed |
| Noise (five reruns averaged 70% with a ~4 point gap) | keep a change only if it beats that gap |
| Overfitting (a pasted example reply lifted only train) | train/test split; keep only if both rise beyond noise |
| Trade-offs | one goal per climb, a floor for the rest |

Its warning: a support assistant scored 62% → 91% while still burying the delivery date in the third paragraph. Read outputs, not just numbers. Never paste failure content into prompts; keep reference answers out of reach.

**The factory gets evals too:** `evals/factory/` built from real tickets (ticket, merged PR as reference, graders for outcome and for agreement with a human's review and merge-danger calls). Re-run it when changing models, agents or skills.

## Verification: runtime, UI properties, formal

- **Runtime (every behaviour change).** `/harness:create-verification-skill` (pstack) interviews the repo and generates `.claude/skills/verify-<app>/`: Launch, Doctor, Drive, Evidence, Cleanup, and a feature map. QA follows it locally or in the cloud and saves evidence to `.factory/evidence/<ticket>/`. `/harness:maintain-verification-skill` keeps the map current.
- **UI properties (tickets that list it).** [Bombadil](https://github.com/antithesishq/bombadil) explores a web or terminal UI by itself and checks `always(...)` / `eventually(...).within(...)` properties in every state it reaches. QA runs it time-boxed; long runs go nightly.
- **Formal (opt-in per property).** `/harness:create-formal-verification-skill` builds a check for the one property where a bug costs most and tests reach least: TLA+/TLC for ordering and concurrency, Lean for numeric or algebraic invariants. `/harness:statechart` explains counterexamples.

## Code standards and guardrails

- **Comments are rare**: only for constraints from outside our code, public API contracts, or issue/RFC links. The engineer runs `/harness:no-comments`; the reviewer runs `comment-sicko`, and every comment it condemns is a finding.
- **Rules every session loads** (`plugins/factory/RULES.md`): PRs only; no push to `main`, force-push or self-merge; tests first; never weaken a test, lint rule or type; prove behaviour at runtime; no secrets or real user data; PR bodies with Summary, Evidence, Merge Danger.
- **Enforced:** a `PreToolUse` hook blocks force-push, push to `main`, `gh pr merge`, `--no-verify`, `reset --hard`, `clean -f`, `branch -D` and discarding all changes; app settings deny `.env*`; station agents are scoped (tests-only, no-tests, read-only); branch protection requires all four checks.

## Trust ramp and known limits

- [ ] Weeks 1–2: merge every PR yourself; note where your risk call differs from Claude Review's.
- [ ] Tighten `risk-paths.txt`, `docs/RISK.md` and the review skill until they agree with you.
- [ ] Build `evals/factory/` from those PRs.
- [ ] Auto-merge is on at `low`; later consider `FACTORY_AUTOMERGE_MAX_RISK=medium`, or `FACTORY_AUTOMERGE=off` to stop it. High-risk PRs and factory files always keep a human.

**Cloud sessions need the account plugin.** A cloud session ignores the marketplace in a repo's `.claude/settings.json`, because adding it needs the workspace trust dialog, which cloud sessions don't show. Without the account plugin, `/harness:start` doesn't exist there; the app template's `CLAUDE.md` tells agents to stop and say so instead of building outside the factory.

**Check on first use:** the CI rework workflow pushes as the Claude GitHub App so its commits retrigger CI; watch the first real run. Plugin agents ignore `permissionMode`, `hooks` and `mcpServers` frontmatter, so permissions live in each app's settings. Claude Ship and Claude Tag need Team or Enterprise; Claude Ship isn't available with the HIPAA configuration, ZDR or customer-managed keys.

## Working on the harness

- Bump `plugins/factory/.claude-plugin/plugin.json` `version` on every release and tag it `vX.Y.Z`; apps pin the tag in their caller workflows.
- Re-vendor third-party skills with `scripts/sync-skills.sh` (pinned SHAs at the top), then review the diff. Don't edit vendored skills in place.
- `validate.yml` checks that every manifest, workflow, agent and skill parses on each PR.

## Sources

- [mattpocock/skills](https://github.com/mattpocock/skills) (MIT): grilling, to-spec, to-tickets, tdd, code-review, pr (Merge Danger), software-factory vocabulary
- [pstack](https://github.com/backnotprop/pstack), mirror of `cursor/plugins/pstack` by poteto (MIT): verification and formal-verification skill generators, statechart, no-comments
- [Bombadil](https://github.com/antithesishq/bombadil) by Antithesis
- [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) · [Automating eval design and hillclimbing with Claude](https://claude.dev/blog/automating-eval-design-and-hillclimbing/) · ClaudeDevs video, 15 Dec 2026
- Claude Code docs: [plugins](https://code.claude.com/docs/en/plugins-reference), [subagents](https://code.claude.com/docs/en/sub-agents), [GitHub Actions](https://code.claude.com/docs/en/github-actions), [PR Steward](https://code.claude.com/docs/en/pr-steward), [Claude Ship](https://code.claude.com/docs/en/claude-ship), [Claude Approvals](https://code.claude.com/docs/en/approvals), [Claude Tag](https://claude.com/blog/claude-tag-generally-available-in-slack)
