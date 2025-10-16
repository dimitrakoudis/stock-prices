.PHONY: sync lint format type-check test run-api run-pull-cron run-load-consumer dev-postgres-up dev-postgres-down dev-kafka-up dev-kafka-down

sync:
	uv sync

lint:
	ruff check . --fix

format:
	ruff format .

type-check:
	mypy .

test:
	pytest

code-quality:
	make lint
	make format
	make type-check
	make test

run-api:
	uv sync --package api --reinstall
	uv sync --all-packages
	uv run --package api python -m projects.api

run-pull-cron:
	uv sync --package pull-cron --reinstall
	uv sync --all-packages
	uv run --package pull-cron python -m projects.pull_cron

run-load-consumer:
	uv sync --package load-consumer --reinstall
	uv sync --all-packages
	uv run --package load-consumer python -m projects.load_consumer

run-db-migrations-revision:
	uv sync --package db_migrations --reinstall
	@if [ -z "$(msg)" ]; then echo "Usage: make db-create-migration msg='your message'"; exit 1; fi
	uv run --package db_migrations python -m projects.db_migrations revision --autogenerate -m "$(msg)"

run-db-migrations-upgrade:
	uv sync --package db_migrations --reinstall
	uv run --package db_migrations python -m projects.db_migrations upgrade head

run-db-migrations-downgrade:
	uv sync --package db_migrations --reinstall
	uv run --package db_migrations python -m projects.db_migrations downgrade -1

dev-postgres-up:
	docker compose -f development/postgres/compose.yml up -d

dev-postgres-down:
	docker compose -f development/postgres/compose.yml down

dev-kafka-up:
	docker compose -f development/kafka/compose.yml up -d

dev-kafka-down:
	docker compose -f development/kafka/compose.yml down
