#!/usr/bin/env bash
# Loads the factory rules into every session of a repo that enables the plugin, and prepares cloud sessions.
set -uo pipefail
root="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
project="${CLAUDE_PROJECT_DIR:-.}"

sed "s#\${CLAUDE_PLUGIN_ROOT}#$root#g" "$root/RULES.md"

cd "$project" || exit 0
if [[ "${CLAUDE_CODE_REMOTE:-}" == "true" ]] && grep -q '^setup:' Makefile 2>/dev/null; then
  make setup >/tmp/factory-setup.log 2>&1 || echo "make setup failed; see /tmp/factory-setup.log before running gates."
fi
if [[ ! -f docs/architecture/COMMANDMENTS.md ]]; then
  echo "Factory note: this repo has no factory scaffolding yet. Run /factory:init."
elif grep -q 'STATUS: DRAFT' docs/architecture/COMMANDMENTS.md; then
  echo "Factory note: the architecture commandments are still a draft. Run /factory:foundation before any feature work."
fi
exit 0
