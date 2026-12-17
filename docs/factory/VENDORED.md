# Vendored skills

Third-party skills are copied into `.claude/skills/` at pinned commits, so every runner (your laptop, a cloud session, CI, a Slack sandbox) sees exactly the same instructions. Both sources are MIT-licensed; their licences are in `licenses/`.

Re-sync or upgrade with `scripts/factory/sync-skills.sh`: bump the SHA at the top, run it, read the diff, and open the change as a `factory` PR (it needs a human approval, like every change under `.claude/`).

Don't edit vendored files in place. To change behaviour, change the factory's own skills (`factory`, `factory-foundation`, `factory-review`, `factory-rework`) or the agents in `.claude/agents/`.

Many of these skills are user-invoked only (`disable-model-invocation: true`), so the model can't start them on its own. The factory skills follow them by reading their `SKILL.md` directly, which is why they are vendored at known paths rather than installed as a plugin. You can still type any of them yourself, for example `/grill-me`.

## Matt Pocock's skills, `mattpocock/skills@61703f8`

| Skill | Used for |
| - | - |
| `grill-me`, `grilling`, `grill-with-docs`, `domain-modeling` | grilling the human, keeping `GLOSSARY.md` and ADRs current |
| `to-spec`, `to-tickets` | spec issue; vertical-slice tickets with blocking edges |
| `implement`, `implement-spec`, `wayfinder` | alternative build flows for large or fuzzy work |
| `tdd`, `codebase-design`, `prototype`, `diagnosing-bugs`, `research` | station agents' working methods |
| `code-review` | two-axis review (spec, standards) used by the reviewer and Claude Review |
| `pr` | PR body with Merge Danger (door type, blast radius) |
| `triage`, `setup-matt-pocock-skills`, `ask-matt`, `retro`, `handoff`, `to-questionnaire`, `wait-what`, `wizard`, `writing-for-agents`, `improve-codebase-architecture` | supporting workflows |
| `software-factory` (in progress upstream) | shared vocabulary for the factory design |

The repo is already configured as `/setup-matt-pocock-skills` would configure it: GitHub issues, default triage labels, single-context domain docs (`docs/agents/`).

## poteto's pstack, `backnotprop/pstack@51534cf` (mirror of `cursor/plugins/pstack`)

| Skill / agent | Used for |
| - | - |
| `create-verification-skill`, `maintain-verification-skill` | the project's `verify-<app>` runtime verification skill |
| `create-formal-verification-skill`, `maintain-formal-verification-skill`, `statechart` | TLA+ / Lean checks and reading their counterexamples |
| `no-comments` + `comment-sicko` agent, `why` | enforcing the minimal-comments rule |
| `blast-radius`, `how`, `reflect`, `correct`, `unslop` | impact analysis, explaining subsystems, encoding lessons, writing |
| `principle-*` (selected), `typescript-best-practices` | engineering principles the agents cite |

Upstream pstack is updated often; check `SYNC-LOG.md` in the mirror before bumping.

## Not vendored

- The **claude-api** skill (`/claude-api build-eval`, `/claude-api hillclimb`) ships inside Claude Code itself. Run `claude update` to get the current version.
- **Bombadil** is a tool, not a skill: installed per project in the foundation phase.
