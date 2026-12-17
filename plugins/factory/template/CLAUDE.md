# {{PROJECT_NAME}}

{{PROJECT_DESCRIPTION}}

This repo is built with the `factory` plugin from [24dev/harness](https://github.com/24dev/harness). Its rules load into every session; the project-specific ones are below.

- Architecture rules: `docs/architecture/COMMANDMENTS.md` (overrides everything except the human)
- Domain terms: `GLOSSARY.md` · decisions: `docs/adr/`
- Gates: `make setup lint typecheck test eval verify`
- Build anything: `/factory:run <requirement>`

## Project notes

_Stack, run commands and anything an agent needs that the architecture docs don't cover. Filled in by `/factory:foundation`._
