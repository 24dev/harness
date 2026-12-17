# Foundation phase

Optional phase 0, run with `/harness:foundation` when the human wants the architecture settled. Feature work doesn't wait for it. The skill holds the steps; this page says what it must leave behind.

## Deliverables

| Deliverable | Where | Done when |
| - | - | - |
| Ten commandments | `docs/architecture/COMMANDMENTS.md` | human-approved, `STATUS: DRAFT` removed, each rule checkable, `Enforced by tooling` filled |
| Architecture docs | `docs/architecture/SYSTEM.md`, `API.md`, `DATA.md`, `SECURITY-PRIVACY.md`, `QUALITY.md` | each exists, or an ADR explains why not |
| ADRs | `docs/adr/` | one per significant decision, `accepted` by the human |
| Glossary | `GLOSSARY.md` | product terms from grilling |
| Gates | `Makefile` `*_CMD` variables; `.github/factory/setup-toolchain.sh` (used by CI and the rework loop) | `make ci` runs real lint (strict), typecheck (strict) and tests |
| Architecture checks | wired into `make lint` | module boundaries and contract rules enforced by a tool |
| Runtime verification | `.claude/skills/verify-<app>/` | generated and proven end to end; `VERIFY_CMD` runs its smoke journey |
| UI properties | `verify/bombadil/` | for a web UI: defaults plus product invariants |
| Evals | `evals/<suite>/`, `EVAL_CMD` | suite with validated grader and baseline, or ADR + `EVAL_OPTIONAL := true` |
| Formal check | a `create-formal-verification-skill` skill | only if grilling found a costly ordering or concurrency property |
| Brakes on | branch protection, labels, secrets | `plugins/factory/scripts/protect-repo.sh <owner/repo>` (from a harness checkout) run, `SETUP-CHECKLIST.md` complete |

## Strictness defaults to start from

These are the defaults the architect proposes; the human can override them by ADR.

- **Types**: the strictest mode the language offers (for TypeScript: `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, no `any`).
- **Lint**: errors, not warnings; no inline disables without a linked reason; a rule against comment noise where the linter has one.
- **Tests**: behaviour tests through public interfaces; a coverage floor on changed lines rather than a global percentage; mutation testing on the riskiest modules when the stack has a good tool.
- **Contracts**: one schema source per API or event, with generated types on both sides and a breaking-change check in CI.
- **Data**: forward-only migrations, checked by a migration linter; synthetic seed data.
- **Dependencies**: lockfile committed; a licence and vulnerability check in `make lint`.
