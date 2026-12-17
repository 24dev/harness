# The gate contract. CI, hooks and every agent run these targets and nothing else.
# The foundation phase (/factory-foundation) fills in the *_CMD variables for the chosen stack.
# An empty command passes only while the repo has no application code; after that it fails CI.

SETUP_CMD ?=
LINT_CMD ?=
TYPECHECK_CMD ?=
TEST_CMD ?=
EVAL_CMD ?=
VERIFY_CMD ?=

GATE := ./scripts/factory/gate.sh

.PHONY: setup lint typecheck test eval verify ci

setup:
	@$(GATE) setup $(SETUP_CMD)

lint:
	@$(GATE) lint $(LINT_CMD)

typecheck:
	@$(GATE) typecheck $(TYPECHECK_CMD)

test:
	@$(GATE) test $(TEST_CMD)

eval:
	@$(GATE) eval $(EVAL_CMD)

verify:
	@$(GATE) verify $(VERIFY_CMD)

ci: lint typecheck test
