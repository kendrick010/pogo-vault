.DEFAULT_GOAL := help

.PHONY: help install sync lock upgrade test format format-check ingest

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  %-10s %s\n", $$1, $$2}'

install: sync ## Set up the environment (alias for sync)

sync: ## Sync the environment with the project
	uv sync

lock: ## Update uv.lock
	uv lock

upgrade: ## Upgrade all dependencies and sync
	uv lock --upgrade
	uv sync

test: ## Run tests
	uv run pytest	

format: ## Format code with Ruff
	uv run ruff format .

format-check: ## Check formatting without changing files
	uv run ruff format --check .

ingest: ## Ingest recording
	uv run pogo-vault ingest $(if $(INGEST_ARGS),$(INGEST_ARGS),$(ARGS))