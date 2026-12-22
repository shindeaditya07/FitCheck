# Eval and copy-check targets. Not implemented yet: each one says SKIPPED instead of passing silently.
# AGENTS.md: never claim a command passed without running it. A SKIPPED line is not a pass.

.PHONY: eval-smoke eval copy-check

eval-smoke: ## Rules cases, ranking validators, recorded outputs (arrives with p1-rules-cases and the engine)
	@echo "SKIPPED eval-smoke: no rules cases or engine yet"

eval: ## Live ranking eval, costs real money (Phase 3)
	@echo "SKIPPED eval: Phase 3"

copy-check: ## Gendered-word scan (arrives with feature/p1-rules-cases, scripts/copy_check.py)
	@echo "SKIPPED copy-check: scripts/copy_check.py does not exist yet"
