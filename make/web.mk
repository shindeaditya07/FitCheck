# Frontend targets. Owner: Aditya. Type generation waits for openapi/openapi.yaml to be on develop.

.PHONY: lint-frontend test-frontend build-frontend generate-types check-types

lint-frontend: ## eslint + prettier 
	@if [ -d apps/web ]; then cd apps/web && npm run lint; \
	else echo "SKIPPED lint-frontend: apps/web does not exist yet (feature/p1-web-foundation)"; fi

test-frontend: ## vitest 
	@if [ -d apps/web ]; then cd apps/web && npm test; \
	else echo "SKIPPED test-frontend: apps/web does not exist yet (feature/p1-web-foundation)"; fi

build-frontend: ## typecheck and production build
	cd apps/web && npm run build

generate-types: ## Regenerate API types from OpenAPI (not implemented yet)
	@echo "SKIPPED generate-types: no OpenAPI file or apps/web yet"

check-types: ## Verify committed API types match OpenAPI (not implemented yet)
	@echo "SKIPPED check-types: no OpenAPI file or apps/web yet"
