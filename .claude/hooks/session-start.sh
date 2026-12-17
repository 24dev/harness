#!/usr/bin/env bash
# Prepares cloud sessions (Claude Code on the web, Claude Tag sandboxes) so gates can run immediately.
set -uo pipefail
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

if [[ "${CLAUDE_CODE_REMOTE:-}" == "true" ]] && grep -q '^setup:' Makefile 2>/dev/null; then
  make setup >/tmp/factory-setup.log 2>&1 || echo "make setup failed; see /tmp/factory-setup.log before running gates."
fi

if grep -q 'STATUS: DRAFT' docs/architecture/COMMANDMENTS.md 2>/dev/null; then
  echo "Factory note: the architecture commandments are still a draft. Run /factory-foundation before any feature work."
fi
exit 0
