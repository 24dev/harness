# Merge danger and human review

Every PR declares its merge danger, after Matt Pocock's `pr` skill: a **door type** and a **blast radius**. Claude Review checks the author's call and makes its own; the stricter one wins.

## Door type

- **Two-way door**: reverting the PR fully undoes it. Most code changes.
- **One-way door**: reverting doesn't undo it, or the harm happens before anyone can revert. In this repo:
  - schema migrations that drop, rename or rewrite data; backfills; deletions;
  - breaking changes to a published API, event, file format, or the device–app protocol (old devices and app versions in the field can't be reverted);
  - how health data is collected, stored, shared, retained or consented; anything sending data to a new third party, including an LLM provider;
  - authentication, authorisation, encryption and secrets;
  - infrastructure, CI, branch protection, and the factory itself (`.claude/`, `.github/`, `scripts/factory/`);
  - `COMMANDMENTS.md` and accepted ADRs;
  - user-facing health claims or safety messaging.

## Blast radius

One word for who is hurt if the change is wrong: `none`, `module`, `app`, `users`, `data`, `everyone`.

## Risk level and what it means

| Risk | When | Merge |
| - | - | - |
| low | two-way door, blast radius `none`, `module` or `app`, under ~400 changed lines | merges on green checks (auto-merge, once on) |
| medium | two-way door touching several modules, or a large diff | merges on green checks; auto-merge only if `FACTORY_AUTOMERGE_MAX_RISK=medium` |
| high | any one-way door, or blast radius `users`, `data` or `everyone` | waits for a human approval on the latest commit |

Paths in `.github/factory/risk-paths.txt` always need a human, whatever the risk call. Add a path there whenever a human catches a risky change the review called low: that is how the brakes learn.
