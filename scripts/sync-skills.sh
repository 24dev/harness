#!/usr/bin/env bash
# Re-vendors third-party skills at the pinned commits below. Bump a SHA, run, review the diff, commit.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
SKILLS="$ROOT/plugins/factory/skills"
AGENTS="$ROOT/plugins/factory/agents"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

MATT_REPO="https://github.com/mattpocock/skills"
MATT_SHA="61703f8"
PSTACK_REPO="https://github.com/backnotprop/pstack"
PSTACK_SHA="51534cf"

MATT_SKILLS=(
  engineering/ask-matt engineering/code-review engineering/codebase-design engineering/diagnosing-bugs
  engineering/domain-modeling engineering/grill-with-docs engineering/implement engineering/implement-spec
  engineering/improve-codebase-architecture engineering/pr engineering/prototype engineering/research
  engineering/retro engineering/setup-matt-pocock-skills engineering/tdd engineering/to-spec
  engineering/to-tickets engineering/triage engineering/wayfinder engineering/wizard
  productivity/grill-me productivity/grilling productivity/handoff productivity/to-questionnaire
  productivity/wait-what productivity/writing-for-agents
  in-progress/software-factory
)
PSTACK_SKILLS=(
  create-verification-skill maintain-verification-skill
  create-formal-verification-skill maintain-formal-verification-skill statechart
  no-comments why how blast-radius unslop reflect correct
  principle-prove-it-works principle-test-behavior-not-implementation principle-fix-root-causes
  principle-boundary-discipline principle-model-the-domain principle-type-system-discipline
  principle-make-operations-idempotent principle-subtract-before-you-add
  typescript-best-practices
)
PSTACK_AGENTS=(comment-sicko)

fetch() {
  local repo="$1" sha="$2" dir="$3"
  git init -q "$dir"
  git -C "$dir" remote add origin "$repo"
  git -C "$dir" fetch -q --depth 1 origin "$sha" 2>/dev/null || git -C "$dir" fetch -q origin
  git -C "$dir" checkout -q "$sha"
}

fetch "$MATT_REPO" "$MATT_SHA" "$TMP/matt"
fetch "$PSTACK_REPO" "$PSTACK_SHA" "$TMP/pstack"

mkdir -p "$SKILLS" "$AGENTS"
for s in "${MATT_SKILLS[@]}"; do
  name="$(basename "$s")"
  rm -rf "${SKILLS:?}/$name"
  cp -R "$TMP/matt/skills/$s" "$SKILLS/$name"
done
for s in "${PSTACK_SKILLS[@]}"; do
  rm -rf "${SKILLS:?}/$s"
  cp -R "$TMP/pstack/skills/$s" "$SKILLS/$s"
done
for a in "${PSTACK_AGENTS[@]}"; do
  cp "$TMP/pstack/agents/$a.md" "$AGENTS/$a.md"
done
sed -i.bak '0,/^description: /s//model: haiku\ndescription: /' "$AGENTS/comment-sicko.md" && rm -f "$AGENTS/comment-sicko.md.bak"

cp "$TMP/matt/LICENSE" "$ROOT/plugins/factory/docs/licenses/mattpocock-skills.LICENSE"
cp "$TMP/pstack/LICENSE" "$ROOT/plugins/factory/docs/licenses/pstack.LICENSE"
echo "Vendored mattpocock/skills@$MATT_SHA and pstack@$PSTACK_SHA. Review with: git diff --stat"
