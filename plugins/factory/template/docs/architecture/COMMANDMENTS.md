# The Commandments

STATUS: DRAFT

Every agent reads this file before touching code, and the Claude Review check fails any PR that breaks it. It is written once, in the foundation phase (`/factory:foundation`), after the human has been grilled on the product, and changes only through an ADR that the human approves.

Each commandment is one rule an agent can check against a diff, followed by the reason. Rules that tooling enforces (lint, types, dependency-cruiser, schema checks) say which tool enforces them, so reviewers don't duplicate the tool.

Until the foundation phase replaces this draft, the defaults below hold. The foundation phase keeps, sharpens or replaces each one, then deletes the `STATUS: DRAFT` line.

## Defaults until the foundation phase runs

1. **The domain is the boundary.** Code is organised by domain module (deep modules, small public interfaces), not by technical layer. Callers reach a module only through its entry point. _Why: agents change one module at a time without breaking others._
2. **Contracts first.** Every API, event and storage schema is declared in a typed, versioned contract before it is implemented, and both sides are generated or checked from it. Breaking a published contract is a one-way door and needs human approval. _Why: mismatched contracts are the cheapest bug to prevent and the most expensive to find._
3. **The database is designed, not accreted.** Schema changes go through forward-only migrations with a tested rollback or expand–contract plan. No destructive migration without a human-approved ADR. _Why: data loss can't be undone._
4. **Personal data is minimised and protected.** Personal data (and special-category data such as health data, if the product touches it) is minimised, encrypted at rest and in transit, never logged, and never sent to a third party (including an LLM provider) without a documented lawful basis and consent path. Fixtures are synthetic. _Why: UK GDPR / GDPR, and user trust is the product._
5. **Make illegal states unrepresentable.** Parse at the edges into domain types; no `any`, no unchecked casts, no stringly-typed domain concepts. _Why: the type checker is the cheapest reviewer._
6. **Tests describe behaviour.** Tests exercise public interfaces with real collaborators where cheap, and fakes only at true external boundaries (network, device, clock, vendor). Every bug fix starts with a failing test. _Why: implementation-coupled tests block refactors and lie about safety._
7. **Operations are idempotent and retry-safe.** Anything triggered by a device sync, webhook, queue or retry can run twice without harm. _Why: clients reconnect, networks drop, and duplicates are normal._
8. **Fail loudly, recover deliberately.** No swallowed errors; errors are typed and carry context. Observability (structured logs without PII, metrics, traces) is part of done. _Why: an agent can only fix what it can see._
9. **Prove it runs.** A change is done when it has been exercised at runtime as a user would (the `verify-*` skill) and, for AI-facing behaviour, scored by the eval suite. _Why: passing tests is necessary, not sufficient._
10. **Code speaks; comments are rare.** Names, types and structure carry meaning. Comments only for constraints imposed from outside our code, public API contracts, or links to an issue/RFC. _Why: comments rot, and agents believe them._

## Enforced by tooling

_Filled in by the foundation phase: which rule each linter, type setting, architecture check and schema check enforces._
