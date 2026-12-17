# Harness

This repo is the software factory harness: a Claude Code plugin marketplace (`.claude-plugin/marketplace.json`) with one plugin, `plugins/factory`, plus reusable GitHub workflows in `.github/workflows/`. App repos install the plugin and call the workflows; nothing here is copied into them except `plugins/factory/template/`, via `/harness:init`. The design is in `README.md`.

## Working here

- Factory behaviour lives in `plugins/factory/agents/`, `plugins/factory/skills/{start,foundation,init,review,rework}/`, `plugins/factory/RULES.md` and `plugins/factory/scripts/`. Vendored skills under `plugins/factory/skills/` are pinned copies: change them only with `scripts/sync-skills.sh`.
- In skill and agent files, refer to plugin files as `${CLAUDE_PLUGIN_ROOT}/…` (substituted at load time). Refer to app-repo files by their path in the app repo.
- Keep agent models deliberate: Opus only for planning, architecture, formal verification and evals; Sonnet for stations and CI; Haiku for chores.
- Every change keeps the app-facing contract stable or bumps `version` in `plugins/factory/.claude-plugin/plugin.json`; releases are tagged `vX.Y.Z` and apps pin the tag.
- Before pushing: `.github/workflows/validate.yml` checks must pass (manifests, workflows, agent and skill frontmatter, shell and Python syntax). Run its steps locally.
- Same git rules as the factory: PRs only, no force-push, never merge yourself.
