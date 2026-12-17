#!/usr/bin/env bash
# PreToolUse guard: blocks git/gh commands that would bypass the factory's brakes. Exit 2 blocks the call.
set -euo pipefail

input="$(cat)"
if command -v jq >/dev/null 2>&1; then
  cmd="$(printf '%s' "$input" | jq -r '.tool_input.command // ""')"
else
  cmd="$(printf '%s' "$input" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))')"
fi

block() {
  echo "Blocked by factory guard: $1. Land work through a PR on a feature branch; escalate to the human if you think this is needed." >&2
  exit 2
}

normalized="$(printf '%s' "$cmd" | tr -s '[:space:]' ' ')"

case "$normalized" in
  *"git push"*"--force"*|*"git push"*" -f"*|*"git push"*"+"*) block "force push" ;;
  *"git push"*" origin main"*|*"git push"*" origin master"*|*"git push"*":main"*|*"git push"*":master"*) block "push to the default branch" ;;
  *"git reset --hard"*) block "git reset --hard" ;;
  *"git clean -f"*|*"git clean -d"*|*"git clean -x"*) block "git clean" ;;
  *"git branch -D"*) block "force-deleting a branch" ;;
  *"git checkout ."*|*"git restore ."*) block "discarding all working-tree changes" ;;
  *"gh pr merge"*) block "merging a PR (merges happen through branch protection and auto-merge only)" ;;
  *"--no-verify"*) block "skipping git hooks" ;;
esac

branch="$(git -C "${CLAUDE_PROJECT_DIR:-.}" branch --show-current 2>/dev/null || true)"
if [[ "$normalized" == *"git push"* && ( "$branch" == "main" || "$branch" == "master" ) ]]; then
  block "push while on the default branch"
fi

exit 0
