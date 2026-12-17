# Glossary

Domain terms for {{PROJECT_NAME}}. Use these words, and only these, in code, tests, tickets and PRs. The `domain-modeling` skill adds terms as grilling resolves them.

## Factory terms

**Factory**: the system of agents, gates and workflows that turns requirements into merged code.
**Requirement**: what the human asks for. Becomes a spec.
**Spec**: the agreed description of a requirement, published as a GitHub issue.
**Ticket**: one vertical slice of a spec, sized for one fresh agent context, with blocking edges to other tickets.
**Frontier**: the tickets whose blockers are all closed.
**Station**: one fixed step a ticket passes through (test engineer, software engineer, QA, standards & spec review, QC judge, formal verification).
**Gate**: a deterministic check run through the Makefile (lint, typecheck, test, eval, verify).
**Brake**: anything that can stop a change from merging: gates, automated review, the merge gate, human review.
**Merge danger**: a PR's door type (one-way or two-way) and blast radius, which decide whether a human must approve it.

## Product terms

_Added during the foundation phase and grilling sessions._
