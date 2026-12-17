---
name: foundation
description: "Phase 0 for a new project in the factory: grill the human on the product, have the architect draft the architecture docs and ADRs, settle the ten commandments, then wire the stack's lint, types, tests, runtime verification, evals and formal checks into the Makefile gates. Use when docs/architecture/COMMANDMENTS.md says STATUS: DRAFT, or when the user types /factory:foundation."
---

# Factory foundation

No feature work starts until this phase is done. Its output is the set of documents every later agent treats as fixed, and a repo where `make ci` means something. Run it attended: the decisions here are mostly one-way doors.

Read `${CLAUDE_PLUGIN_ROOT}/docs/PIPELINE.md` and `${CLAUDE_PLUGIN_ROOT}/docs/FOUNDATION.md` first.

## 1. Grill on the product

Follow `${CLAUDE_PLUGIN_ROOT}/skills/grilling/SKILL.md` with `${CLAUDE_PLUGIN_ROOT}/skills/domain-modeling/SKILL.md`. Cover, one question at a time, recommended answer first:

- Users, the jobs they hire the product for, and the claims the product makes (wellness vs medical claims changes the regulatory picture).
- Surfaces: device firmware, companion mobile app, backend, web, data pipeline, integrations (Apple Health, Google Health Connect, others). Which are in this repo.
- Data: what health data is collected, where it is processed and stored, retention, deletion, consent, cross-border transfers, who inside the company can see it.
- AI: any LLM-generated or model-driven output a user sees. This decides whether the QC judge and an eval suite are mandatory.
- Team and runtime constraints: languages the human wants, hosting, budget, offline behaviour, scale for the next year.

Record terms in `GLOSSARY.md` as they resolve.

## 2. Draft the architecture

Start the `architect` agent with a pointer to the grilling notes. It drafts `SYSTEM.md`, `API.md`, `DATA.md`, `SECURITY-PRIVACY.md`, `QUALITY.md` and the ADRs, and returns the list of one-way doors and open questions.

Grill the human on exactly that list. Update the drafts and mark each approved ADR `accepted`.

## 3. Settle the commandments

Rewrite `docs/architecture/COMMANDMENTS.md` with the human: keep, sharpen or replace each default so there are ten rules, each checkable against a diff, each with its reason, and fill the `Enforced by tooling` section. Remove the `STATUS: DRAFT` line only when the human approves the final text.

## 4. Wire the gates

Plan the remaining work as tickets with `${CLAUDE_PLUGIN_ROOT}/skills/to-tickets/SKILL.md` and run them through the normal line (`factory` skill, step 5). The tickets, in dependency order:

1. **Scaffold**: the chosen stack's skeleton, package manager, formatter, strict linter config and strict type config. Set `SETUP_CMD`, `LINT_CMD`, `TYPECHECK_CMD`, `TEST_CMD` in the `Makefile`, and make `.github/factory/setup-toolchain.sh` install the stack on a CI runner (CI and the rework loop both call it); optionally swap the CI step for the stack's setup action with a dependency cache.
2. **Architecture checks**: tooling that enforces module boundaries and contract rules (for TypeScript, dependency-cruiser; for others, the equivalent), wired into `make lint`.
3. **Runtime verification**: run `${CLAUDE_PLUGIN_ROOT}/skills/factory:create-verification-skill/SKILL.md` to generate `verify-<app>` with a feature map, proven end to end. Set `VERIFY_CMD` to its smoke journey. For a web UI, add Bombadil (`npm install --save-dev @antithesishq/bombadil` or the release binary) with the default properties plus product invariants in `verify/bombadil/`, and a time-boxed run in the verify skill.
4. **Evals**: if any user-facing output is model-generated, the `eval-engineer` builds the first suite and sets `EVAL_CMD`. If not, add an ADR saying so and set `EVAL_OPTIONAL := true` in the Makefile.
5. **Formal verification** (when the grilling found a costly ordering or concurrency property, for example device sync or consent state): run `${CLAUDE_PLUGIN_ROOT}/skills/factory:create-formal-verification-skill/SKILL.md` for that property.

## 5. Turn on the brakes

Ask the human to run, as a repo admin, `${CLAUDE_PLUGIN_ROOT}/scripts/protect-repo.sh` (labels and branch protection) and to finish the one-time setup in `${CLAUDE_PLUGIN_ROOT}/docs/SETUP-CHECKLIST.md` (GitHub App, secrets, optional Claude Ship agents, Slack). Don't run admin changes yourself.

## Done when

`COMMANDMENTS.md` has no draft marker, every architecture doc exists or has an ADR explaining its absence, `make ci` runs real lint, types and tests, a `verify-*` skill exists and has been proven, and the eval gate is either wired or recorded as not applicable.
