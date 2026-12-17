# Architecture

These documents are the fixed reference every agent builds against. They are produced in the foundation phase (`/factory-foundation`) before any feature work, and they change only through an ADR in `docs/adr/`.

| File | What it settles | Written by |
| - | - | - |
| `COMMANDMENTS.md` | The ten rules every PR is reviewed against | Foundation phase, human-approved |
| `SYSTEM.md` | Components, runtime topology (device, mobile app, backend, data pipeline), trust boundaries, a diagram | `architect` agent |
| `API.md` | API style, contract format and location, versioning, errors, pagination, auth, idempotency keys | `architect` agent |
| `DATA.md` | Domain model, storage choices, schema conventions, migrations, retention and deletion | `architect` agent |
| `SECURITY-PRIVACY.md` | Data classification, consent, encryption, access, logging rules, LLM data boundaries, regulatory notes | `architect` agent |
| `QUALITY.md` | Stack, lint and type settings, test pyramid, runtime verification, evals, formal verification targets | `architect` agent |

A file that doesn't exist yet hasn't been decided. Agents must not invent the missing decision; they raise it with the orchestrator, which turns it into an ADR or a grilling question.
