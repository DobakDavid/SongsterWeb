.PHONY: help dev build up down logs shell-backend shell-frontend migrate migrate-create test lint format clean

help:
	@echo "Songster - Available commands:"
	@echo "  make dev              Start development environment"
	@echo "  make build            Build Docker images"
	@echo "  make up               Start all services (detached)"
	@echo "  make down             Stop all services"
	@echo "  make logs             Tail logs"
	@echo "  make shell-backend    Open backend shell"
	@echo "  make shell-frontend   Open frontend shell"
	@echo "  make migrate          Run database migrations"
	@echo "  make migrate-create   Create new migration (name=<name>)"
	@echo "  make test             Run all tests"
	@echo "  make test-backend     Run backend tests"
	@echo "  make test-frontend    Run frontend tests"
	@echo "  make lint             Run linters"
	@echo "  make format           Format code"
	@echo "  make clean            Remove containers and volumes"

dev:
	docker compose up --build

build:
	docker compose build

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f

shell-backend:
	docker compose exec backend bash

shell-frontend:
	docker compose exec frontend sh

migrate:
	docker compose exec backend alembic upgrade head

migrate-create:
	docker compose exec backend alembic revision --autogenerate -m "$(name)"

migrate-downgrade:
	docker compose exec backend alembic downgrade -1

test: test-backend test-frontend

test-backend:
	docker compose exec backend pytest -v --tb=short

test-frontend:
	docker compose exec frontend npm run test

lint:
	docker compose exec backend ruff check app/ tests/
	docker compose exec backend mypy app/
	docker compose exec frontend npm run lint

format:
	docker compose exec backend ruff format app/ tests/
	docker compose exec backend ruff check --fix app/ tests/
	docker compose exec frontend npm run format

clean:
	docker compose down -v --remove-orphans
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true

setup-env:
	cp .env.example .env
	@echo "Edit .env and fill in your Spotify credentials and secrets"

generate-keys:
	@python -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_urlsafe(64))"
	@python -c "from cryptography.fernet import Fernet; print('ENCRYPTION_KEY=' + Fernet.generate_key().decode())"
