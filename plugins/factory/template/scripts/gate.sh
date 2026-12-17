#!/usr/bin/env bash
# Runs one gate. Unconfigured gates are tolerated only before any application code exists.
set -euo pipefail

name="$1"
shift
if [[ $# -gt 0 ]]; then
  exec bash -c "$*"
fi

ROOT="$(git rev-parse --show-toplevel)"
factory_paths='^(\.claude/|\.github/|docs/|scripts/gate\.sh$|evals/README\.md$|[^/]+\.md$|Makefile$|\.gitignore$|\.gitattributes$|\.editorconfig$)'
first_app_file="$(git -C "$ROOT" ls-files | grep -vE "$factory_paths" | head -n 1 || true)"

if [[ -z "$first_app_file" ]]; then
  echo "::notice::gate '$name' is not configured yet and there is no application code, so it passes."
  exit 0
fi

upper="$(printf '%s' "$name" | tr '[:lower:]' '[:upper:]')"
if [[ "$name" == "eval" || "$name" == "verify" ]] && grep -q "^${upper}_OPTIONAL := true" "$ROOT/Makefile" 2>/dev/null; then
  echo "::notice::gate '$name' is marked optional for this project (see the ADR that decided it)."
  exit 0
fi

echo "::error::gate '$name' has no command but application code exists (e.g. $first_app_file). Set ${upper}_CMD in the Makefile; see the factory plugin docs (FOUNDATION.md)."
exit 1
