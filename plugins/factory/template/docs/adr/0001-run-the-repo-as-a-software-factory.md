# 1. Run the repo as a software factory

Status: accepted · Date: {{DATE}}

## Context

Work is meant to be done mostly by agents, in parallel, sometimes overnight, with the human approving only risky changes. That needs every agent to work the same way and every change to pass the same brakes.

## Decision

- Work enters through `/harness:start`, which plans with the human (grilling, spec, tickets) and runs each ticket through fixed stations: test engineer, software engineer, QA, standards & spec review, plus QC judge and formal verification when the ticket calls for them.
- Every change lands by PR and must pass the Makefile gates, the Claude Review check and the merge gate. Claude Review classifies merge danger; one-way doors and high-risk changes wait for a human approval.
- Architecture decisions are written down before feature work (`docs/architecture/`) and changed only by ADR.
- The harness (agents, skills, hooks, CI workflows) comes from the `harness` plugin in `24dev/harness`, pinned to a version, so every runner (laptop, cloud session, CI, Slack) behaves the same.

## Consequences

Slower first PRs while the foundation is laid; afterwards, changes are small, reviewed against written rules, and safe to automate further. Auto-merge stays off until the brakes have earned trust (see CI.md in the factory plugin docs).
