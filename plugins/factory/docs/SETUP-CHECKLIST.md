# Setting up a repo for the factory

Once per app repo. Steps marked **you** need a human with admin rights.

1. **You:** create the repo with a first commit on `main` (a README is enough).
2. **You:** install the plugin on every surface you use:
   - **Cloud sessions, Claude Tag in Slack and scheduled tasks:** add the marketplace `24dev/harness` and the `harness` plugin to your claude.ai account at [claude.ai/customize/plugins](https://claude.ai/customize/plugins), then start a new session. Cloud sessions load only account plugins; they ignore marketplaces declared in a repo's `.claude/settings.json`.
   - **Terminal and desktop app:** `/plugin install harness --marketplace 24dev/harness`, then `/reload-plugins`. Repos set up with `/harness:init` also declare it in `.claude/settings.json`, so collaborators get prompted after trusting the folder.
3. In the repo, run `/harness:init <name> <one-line description>`. It opens a PR with the project template: `CLAUDE.md`, `.claude/settings.json`, `Makefile`, `scripts/gate.sh`, `ci.yml`, the four `factory-*.yml` callers, `risk-paths.txt`, architecture and ADR scaffolding, `GLOSSARY.md`, `evals/`.
4. **You:** make sure GitHub Actions is enabled, install the [Claude GitHub App](https://github.com/apps/claude), and add one Actions secret: `ANTHROPIC_API_KEY` (best for CI) or `CLAUDE_CODE_OAUTH_TOKEN` (`claude setup-token`, billed to your subscription).
5. **You:** merge the init PR. Its own review fails closed until the secret exists.
6. **You:** from a harness checkout, run `plugins/factory/scripts/protect-repo.sh <owner/repo>`. It creates the labels, requires `gates`, `evals`, `factory / review` and `factory/merge-gate`, and enables auto-merge support.
7. **You:** in Claude Code on the web, connect GitHub and allow the repo, so cloud sessions and scheduled overnight runs work. Turn on auto-fix for PRs that cloud sessions open (or use PR Steward).
8. Optional, Team/Enterprise: Claude Ship (Code Review; PR Steward in Manual mode with a spend limit; Claude Approvals in observe mode with `docs/templates/approvals.yml`) and Claude Tag in Slack (`SLACK.md`). Claude Ship isn't available with the HIPAA configuration, ZDR or customer-managed keys.
9. Run `/harness:foundation`, attended, and merge its PRs yourself.

Optional repo variables: `FACTORY_AUTOMERGE` (auto-merge is on unless this is `off`), `FACTORY_AUTOMERGE_MAX_RISK`.
