# The production line

The factory turns a requirement into merged code through fixed steps, the same way every time, whether it is started from a terminal, a cloud session, a schedule or Slack.

Planning with the human (the grill, the breakdown quiz and the plan gate below) happens only when they ask for a plan. By default the orchestrator writes a short spec and starts building.

```mermaid
flowchart TD
    R[Requirement<br/>terminal · cloud · Slack · issue] --> O{{Orchestrator<br/>factory skill}}
    O --> G[Grill<br/>grilling · grill-with-docs · domain-modeling]
    G --> S[Spec issue<br/>to-spec]
    S --> T[Tickets as sub-issues<br/>to-tickets · blocking edges]
    T --> P{Plan gate}
    P -->|frontier| L1[Ticket lead #1]
    P -->|frontier| L2[Ticket lead #2]
    P -->|frontier| L3[Ticket lead #n]
    subgraph Line[Station line, one per ticket, own worktree]
      TE[1 Test engineer<br/>red tests] --> SWE[2 Software engineer<br/>green, lint, types]
      SWE --> QA[3 QA<br/>verify-* skill · Bombadil]
      QA --> QC[4 QC judge<br/>if AI output]
      QC --> FV[5 Formal verifier<br/>if invariant]
      FV --> SR[6 Standards & spec review]
      SR -->|fail, max 3| SWE
    end
    L1 --> TE
    SR -->|pass| PR[PR with Merge Danger]
    PR --> CI[CI: gates · evals · Claude Review · merge gate]
    CI -->|fail, max 5| L1
    CI -->|green, low risk| M[Merge<br/>auto-merge when green and low risk]
    CI -->|green, risky| H[Human approval] --> M
```

## Stations

| # | Station | Agent | Runs when | Output | Can it edit code? |
| - | - | - | - | - | - |
| 0 | Orchestrator | main session running `/harness:start` (or `claude --agent harness:orchestrator`) | every requirement | spec, tickets, summary | no |
| 0 | Ticket lead | `ticket-lead`, own worktree | one per frontier ticket | PR, green | no, coordinates |
| 1 | Test engineer | `test-engineer` | always | failing behaviour tests, committed | tests only |
| 2 | Software engineer | `software-engineer` | always, and for every rework | implementation, gates green | yes, not tests |
| 3 | QA | `qa` | always | `.factory/evidence/<ticket>/REPORT.md` | no |
| 4 | QC judge | `qc-judge` | ticket lists `qc-judge` (model-generated output) | `QC.md` | no |
| 5 | Formal verifier | `formal-verifier` | ticket lists `formal-verifier` | `FORMAL.md`, a runnable check | only its model and check |
| 6 | Standards & spec review | `spec-reviewer` + `comment-sicko` | always | `REVIEW.md`, verdict | no |
| — | Architect | `architect` | foundation phase, or a ticket needs an undecided architecture call | architecture docs, ADRs | docs only |
| — | Eval engineer | `eval-engineer` | spec adds or changes AI output; suite missing or saturated; a hillclimb | eval suites, climbs | evals and prompts |

Every station starts with a fresh context and receives pointers (ticket, spec, worktree path, report files), never pasted content. That keeps each agent in the smart zone and makes every hand-off inspectable on disk.

## Loop limits

Every loop is capped so the factory can't spin forever. At the cap, it stops and asks a human.

| Loop | Cap | Then |
| - | - | - |
| Station rework inside a ticket | 3 rounds | ticket lead escalates; orchestrator retries once with a fresh lead, then labels the ticket `ready-for-human` |
| Ticket lead's CI loop on its PR | 5 rounds | labels the PR `factory:rework-in-ci` and reports |
| CI rework workflow (no live agent) | 4 rounds (`FACTORY_MAX_REWORK_ROUNDS`) | `factory:stuck` + `factory:needs-human` |
| Claude Review failing rounds | 5 (`FACTORY_MAX_REVIEW_ROUNDS`) | `factory:stuck` + `factory:needs-human` |
| Parallel ticket leads | 4 | the human can raise it |

## Where a human re-enters

- **Planning**: grilling questions, the ticket breakdown quiz and the plan gate (attended mode only).
- **One-way doors**: tickets labelled `ready-for-human` and questionnaires posted on the spec (unattended mode).
- **Merge gate**: any PR with `factory:needs-human` waits for a human approval on its latest commit.
- **Stuck work**: anything labelled `factory:stuck`.
- **Factory changes**: PRs touching `.claude/`, `.github/`, `docs/architecture/` or `docs/adr/` always need a human approval (`.github/factory/risk-paths.txt`).

## Running modes

| Mode | How to start | Notes |
| - | - | - |
| Live on your machine | `claude` in the repo, then `/harness:start <requirement>`; or `claude --agent harness:orchestrator` | Attended. Ticket leads run in local worktrees. |
| Cloud | Claude Code on the web (or mobile) on this repo, `/harness:start <requirement>` | Survives closing the laptop. Turn on auto-fix for PRs it opens, or rely on PR Steward. |
| Overnight | A scheduled cloud task whose prompt is `/harness:start <issue number>` in unattended mode | Never blocks on you; holds one-way doors; leaves PRs labelled for the CI rework loop. |
| Slack | `@Claude /harness:start <requirement>` in the factory channel (Claude Tag) | See `SLACK.md`. Unattended unless you stay in the thread. |
| Parallel requirements | Separate sessions, one requirement each | Each orchestrator owns its spec; ticket leads use separate worktrees and branches. |

## Vocabulary

This repo uses the software-factory vocabulary from `${CLAUDE_PLUGIN_ROOT}/skills/software-factory/SKILL.md` (task, trigger, run, runner, brakes) and the terms in `GLOSSARY.md`.
