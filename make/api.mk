# Backend targets. Owner: Aditya (setup); Mrunmayee adds targets for her modules in this file.

PY_PATHS := services scripts

.PHONY: lint lint-backend test brd-check

lint: lint-backend lint-frontend ## ruff + mypy (backend), eslint + prettier (frontend)

lint-backend: ## ruff check, ruff format --check, mypy
	uv run ruff check $(PY_PATHS)
	uv run ruff format --check $(PY_PATHS)
	uv run mypy $(PY_PATHS)

test: ## pytest (no live model or network calls)
	uv run pytest

brd-check: ## BRD SHA-256 lock, and every cited requirement ID exists (add --phase N once a phase is built)
	uv run python scripts/check_brd_sha.py
	uv run python scripts/check_req_ids.py
