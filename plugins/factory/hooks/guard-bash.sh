#!/usr/bin/env bash
# PreToolUse guard: blocks git/gh commands that would bypass the factory's brakes. Exit 2 blocks the call.
set -euo pipefail

input="$(cat)"
field() {
  if command -v jq >/dev/null 2>&1; then
    printf '%s' "$input" | jq -r "$1 // \"\""
  else
    printf '%s' "$input" | python3 -c 'import functools,json,sys; print(functools.reduce(lambda d,k: (d or {}).get(k), sys.argv[1].strip(".").split("."), json.load(sys.stdin)) or "")' "$1"
  fi
}
cmd="$(field .tool_input.command)"

block() {
  echo "Blocked by factory guard: $1. Land work through a PR on a feature branch; escalate to the human if you think this is needed." >&2
  exit 2
}

normalized="$(printf '%s' "$cmd" | tr -s '[:space:]' ' ')"
# `git -C <dir> push` must meet the same rules as `git push`.
rules="$(printf '%s' "$normalized" | sed -E 's/git -C [^ ]+ /git /g')"

case "$rules" in
  *"git push"*"--force"*|*"git push"*" -f"*|*"git push"*"+"*) block "force push" ;;
  *"git push"*" origin main"*|*"git push"*" origin master"*|*"git push"*":main"*|*"git push"*":master"*) block "push to the default branch" ;;
  *"git reset --hard"*) block "git reset --hard" ;;
  *"git clean -f"*|*"git clean -d"*|*"git clean -x"*) block "git clean" ;;
  *"git branch -D"*) block "force-deleting a branch" ;;
  *"git checkout ."*|*"git restore ."*) block "discarding all working-tree changes" ;;
  *"gh pr merge"*) block "merging a PR (merges happen through branch protection and auto-merge only)" ;;
  *"--no-verify"*) block "skipping git hooks" ;;
esac

# The branch that matters is the one in the directory the push runs from, which for a ticket lead is its
# worktree and not the project directory: follow `cd <dir>` and `git -C <dir>` up to the push.
push_dir() {
  local dir word previous="" next
  dir="$(field .cwd)"
  dir="${dir:-${CLAUDE_PROJECT_DIR:-.}}"
  set -f
  for word in $normalized; do
    if [[ "$previous" == "cd" || "$previous" == "-C" ]]; then
      next="${word%;}"
      next="${next#[\"\']}"
      next="${next%[\"\']}"
      [[ "$next" == /* ]] || next="$dir/$next"
      # A directory we can't resolve ($VAR, spaces) leaves the previous one in force.
      [[ -d "$next" ]] && dir="$next"
    fi
    [[ "$word" == "push" ]] && break
    previous="$word"
  done
  printf '%s' "$dir"
}

if [[ "$rules" == *"git push"* ]]; then
  branch="$(git -C "$(push_dir)" branch --show-current 2>/dev/null || true)"
  if [[ "$branch" == "main" || "$branch" == "master" ]]; then
    block "push while on the default branch"
  fi
fi

exit 0
