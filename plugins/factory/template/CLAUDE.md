# {{PROJECT_NAME}}

{{PROJECT_DESCRIPTION}}

This repo is built with the `harness` plugin from [24dev/harness](https://github.com/24dev/harness). Its rules load into every session; the project-specific ones are below.

- Architecture rules: `docs/architecture/COMMANDMENTS.md` (overrides everything except the human)
- Domain terms: `GLOSSARY.md` · decisions: `docs/adr/`
- Gates: `make setup lint typecheck test eval verify`
- Build anything: `/harness:start <requirement>`

If `/harness:start` or the other `/harness:` skills aren't available in this session, the plugin isn't installed here. Don't build product changes without it. Tell the human how to install it, then stop:

- Cloud sessions, Claude Tag in Slack and scheduled tasks: add the marketplace `24dev/harness` and the `harness` plugin at claude.ai/customize/plugins, then start a new session.
- Terminal or desktop app: `/plugin install harness --marketplace 24dev/harness`, then `/reload-plugins`.

## Project notes

_Stack, run commands and anything an agent needs that the architecture docs don't cover. Filled in by `/harness:foundation`._
