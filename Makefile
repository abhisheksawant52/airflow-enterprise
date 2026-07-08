.DEFAULT_GOAL := help
.PHONY: help install lint format test dags build up down clean

IMAGE ?= ghcr.io/abhisheksawant52/airflow-enterprise
DAGS_DIR ?= src/dags

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-12s\033[0m %s\n", $$1, $$2}'

install: ## Install package with dev dependencies
	python -m pip install --upgrade pip
	pip install -e ".[dev]"

lint: ## Run ruff and black in check mode
	ruff check src tests
	black --check src tests

format: ## Auto-format the codebase
	ruff check --fix src tests
	black src tests

test: ## Run the test suite
	pytest

dags: ## Byte-compile every DAG to catch syntax errors
	python -m py_compile $(DAGS_DIR)/*.py

build: ## Build local Airflow images via docker compose
	docker compose build

up: ## Start the local Airflow stack (docker compose)
	docker compose up -d

down: ## Stop the local Airflow stack and remove volumes
	docker compose down -v

clean: ## Remove build and cache artifacts
	rm -rf build dist *.egg-info src/*.egg-info .pytest_cache .ruff_cache
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
