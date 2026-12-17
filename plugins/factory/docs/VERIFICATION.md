# Runtime and formal verification

Passing tests is necessary, not sufficient. A change is done when it has run, as a user would use it, and the evidence is on the PR. For the costliest properties, a model checker or proof backs that up.

## 1. Runtime verification: the verify skill

Generated once per app in the foundation phase with `/factory:create-verification-skill` (from poteto's pstack). It interviews the repo and writes `.claude/skills/verify-<app>/` with:

- **Launch**: the exact command to start the app from an empty data dir, and how to tell it's ready;
- **Doctor**: a read-only "is this instance worth driving?" check;
- **Drive**: the harness recipe with real selectors and commands (browser/CDP for web, PTY/tmux for CLI, HTTP for services, a simulator for mobile);
- **Evidence**: what to capture and where (`.factory/evidence/<ticket>/`), and the proof standards: the real user path, not test-only endpoints; the action and the resulting state; side effects checked;
- **Cleanup**: kill only what you started; evidence survives;
- a **feature map**: one file per user-facing feature saying how to reach it, drive it, and what end state proves it.

The generator proves the skill end to end before handing it over. When the app changes, `/factory:maintain-verification-skill` updates the feature map; the QA station flags drift and the ticket lead runs it within the ticket.

QA can run this locally (live on your machine) or in a cloud session; the verify skill says what each needs. `make verify` runs its smoke journey in CI once the stack is wired.

For a wearable, expect several surfaces: the companion app (simulator or emulator), the backend API, and the device link, usually driven through a device simulator or recorded sync sessions. The generator picks the primary surface and notes the rest; run it again per surface.

## 2. UI property testing: Bombadil

[Bombadil](https://github.com/antithesishq/bombadil) (Antithesis) is property-based testing for web and terminal UIs. Instead of scripting journeys, you state what must always hold, and it explores the UI on its own (clicking, typing, scrolling, reloading), checking every property in every state it reaches. It finds the bugs nobody wrote a test for.

- Install: `npm install --save-dev @antithesishq/bombadil` (also ships the TypeScript types), or the release binary, or `nix run github:antithesishq/bombadil`.
- Run: `bombadil test <url> <spec.ts> --output-path <dir>`; inspect with `bombadil inspect <dir>`; reproduce with `--reproduce=<dir>`.
- Specs live in `verify/bombadil/`. Start by re-exporting the defaults and add product invariants as `always(...)` and `eventually(...).within(...)` properties, for example: a reading is never shown without its unit and timestamp; a sync spinner always resolves within N seconds; health data never appears on a signed-out screen; there's always a focused element when a dialog is open.

QA runs Bombadil, time-boxed, on tickets that list it. Longer exploration runs belong in a nightly scheduled job, not on every PR.

## 3. Formal verification: TLA+ and Lean

For a property where a bug costs the most and tests reach the least, `/factory:create-formal-verification-skill` (pstack) builds a project-local skill and a runnable check for that one property, grounded in the actual code. It picks the tool the question calls for:

- **TLA+ / TLC** for event ordering, concurrency and distributed state: device–app sync with retries and reconnects, offline edits merging, consent state machines, idempotent webhook handling.
- **Lean** for algebraic or numeric invariants, such as cycle and window calculations that must hold for every input.
- Or a property-based or model-checking tool in the stack's own language when that reaches the property more cheaply.

`/factory:statechart` explains TLC counterexamples as a sequence of states and actions; `/factory:maintain-formal-verification-skill` keeps the model in step with the code. The `formal-verifier` station runs the check on tickets whose spec names a formal property, and fails the ticket on a counterexample.

Formal checks are opt-in per property, not per PR. Good candidates come up in grilling ("what happens if the band reconnects mid-sync and the upload is retried?").
