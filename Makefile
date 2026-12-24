.DEFAULT_GOAL := help

INVENTORY ?= inventory.db

.PHONY: help install sync lock upgrade test format format-check ingest query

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
	uv run pytest	-v

format: ## Format code with Ruff
	uv run ruff format .

format-check: ## Check formatting without changing files
	uv run ruff format --check .

ingest: ## Ingest recording (usage: make ingest RECORDING=path/to/video.mp4)
	@test -n "$(RECORDING)" || (echo "Usage: make ingest RECORDING=path/to/video.mp4" && exit 1)
	uv run pogo-vault ingest "$(RECORDING)"

query: ## Ask for inventory rules: make query REQUEST="..." INVENTORY=inventory.db
	@test -n "$(REQUEST)" || (echo 'Missing REQUEST. Usage: make query REQUEST="give me three of the weakest pokemon" INVENTORY=inventory.db' && exit 1)
	@test -n "$(INVENTORY)" || (echo 'Missing INVENTORY. Usage: make query REQUEST="..." INVENTORY=inventory.db' && exit 1)
	uv run pogo-vault query "$(REQUEST)" "$(INVENTORY)" $(if $(EXPORT),--export $(EXPORT))