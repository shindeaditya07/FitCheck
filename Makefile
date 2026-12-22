# FitCheck: single entry point for dev tasks. Targets live in make/*.mk, one file per area.
# Needs GNU make, uv and Docker. On Windows run it from WSL or Git Bash.
.DEFAULT_GOAL := help
SHELL := /bin/sh

include make/*.mk

.PHONY: help
help: ## List targets
	@grep -hE '^[a-zA-Z0-9_-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-18s %s\n", $$1, $$2}' | sort
