# Local stack and (later) deploy targets. Owner: Aditya.
# One release, deployed once at the end (OQ-03): deploy targets arrive in the final stage.

.PHONY: up up-app down build

up: ## Start db and minio locally
	docker compose up -d --wait db minio

up-app: ## Start db, minio and the api (needs services/api/main.py)
	docker compose --profile app up -d --build --wait

down: ## Stop the local stack (keeps volumes)
	docker compose --profile app down

build: ## Build the api image
	docker build -f services/api/Dockerfile -t fitcheck-api:local .
