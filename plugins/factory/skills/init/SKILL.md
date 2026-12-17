---
name: init
description: "Set up the current repo to be built by the software factory: copy the project template (CLAUDE.md, settings that enable this plugin, Makefile gates, CI caller workflows, risk paths, architecture and ADR scaffolding, glossary, evals layout) and open it as a PR. Use when a repo has no factory scaffolding, or when the user types /factory:init."
argument-hint: "[project name] [one-line description]"
---

# Factory init

Scaffold a repo so the factory can run in it. The harness itself stays in the plugin; the repo only gets the small, project-specific files in `${CLAUDE_PLUGIN_ROOT}/template/`.

1. Check the repo: `git rev-parse --show-toplevel`, the default branch, and whether it already has a `CLAUDE.md`, `.claude/settings.json`, `Makefile` or `.github/workflows/`. Never overwrite an existing file: merge into it (settings: add the marketplace, plugin and permission entries; Makefile: add the missing gate targets; CLAUDE.md: add the factory section) and say what you merged.
2. If the default branch has no commits, tell the human the repo needs a first commit on its default branch before a PR can target it, and stop.
3. Create the branch `factory/init`.
4. Copy every file under `${CLAUDE_PLUGIN_ROOT}/template/` into the repo root, keeping paths. Replace `{{PROJECT_NAME}}`, `{{PROJECT_DESCRIPTION}}` and `{{DATE}}` (in `CLAUDE.md`, `GLOSSARY.md` and `docs/adr/0001-*`) with the arguments, or ask for them (attended) or infer them from the repo's README (unattended).
5. Set the harness version the repo pins: in each `.github/workflows/factory-*.yml`, the `uses: 24dev/harness/...@<ref>` lines and the `harness_ref` input must name the same tag. Use the newest `v*` tag of `24dev/harness` (`gh api repos/24dev/harness/tags --jq '.[0].name'`), or `main` if there is none yet and say so.
6. Run `make ci` (it passes while there is no application code), commit `chore: set up the software factory`, push, and open the PR with REST (see the factory rules). Use the `pr` skill shape; Merge Danger is a one-way door, blast radius `everyone`.
7. Tell the human what only they can do, in this order:
   - make sure GitHub Actions is enabled and the Claude GitHub App is installed on the repo;
   - add one Actions secret: `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN`;
   - merge the PR (its own review fails closed until the secret exists);
   - run `${CLAUDE_PLUGIN_ROOT}/scripts/protect-repo.sh <owner/repo>` as a repo admin;
   - add the marketplace `24dev/harness` and the `factory` plugin at claude.ai/customize/plugins, so cloud sessions, Claude Tag and scheduled tasks load it (they ignore marketplaces declared in a repo's settings);
   - run `/factory:foundation`.
