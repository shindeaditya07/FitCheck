# Frontend targets. Owner: Aditya. apps/web/ does not exist yet; feature/p1-web-foundation adds it.

.PHONY: lint-frontend test-frontend generate-types check-types

lint-frontend: ## eslint + prettier (skipped until apps/web exists)
	@if [ -d apps/web ]; then cd apps/web && npm run lint; \
	else echo "SKIPPED lint-frontend: apps/web does not exist yet (feature/p1-web-foundation)"; fi

test-frontend: ## vitest (skipped until apps/web exists)
	@if [ -d apps/web ]; then cd apps/web && npm test; \
	else echo "SKIPPED test-frontend: apps/web does not exist yet (feature/p1-web-foundation)"; fi

generate-types: ## Regenerate API types from OpenAPI (not implemented yet)
	@echo "SKIPPED generate-types: no OpenAPI file or apps/web yet"

check-types: ## Verify committed API types match OpenAPI (not implemented yet)
	@echo "SKIPPED check-types: no OpenAPI file or apps/web yet"
