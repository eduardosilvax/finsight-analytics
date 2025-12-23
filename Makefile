.PHONY: help dev test lint format build clean docker-up docker-down migrate seed

# Default target
help:
	@echo "FinSight Analytics - Available Commands"
	@echo "========================================"
	@echo "  dev          : Start local development environment"
	@echo "  test         : Run all tests"
	@echo "  test-unit    : Run unit tests only"
	@echo "  test-int     : Run integration tests only"
	@echo "  lint         : Run linting and type checking"
	@echo "  format       : Format code with black and ruff"
	@echo "  build        : Build Docker images"
	@echo "  docker-up    : Start Docker services"
	@echo "  docker-down  : Stop Docker services"
	@echo "  migrate      : Run database migrations"
	@echo "  seed         : Seed database with sample data"
	@echo "  dbt-run      : Run dbt models"
	@echo "  dbt-test     : Run dbt tests"
	@echo "  clean        : Clean up generated files"

# ===== Development =====

dev: docker-up
	@echo "Starting development servers..."
	poetry run uvicorn src.api.main:app --reload --port 8000 &
	poetry run streamlit run src/streamlit/app.py --server.port 8501

api:
	poetry run uvicorn src.api.main:app --reload --port 8000

streamlit:
	poetry run streamlit run src/streamlit/app.py --server.port 8501

# ===== Testing =====

test:
	poetry run pytest -v --cov=src --cov-report=term-missing

test-unit:
	poetry run pytest tests/unit -v

test-int:
	poetry run pytest tests/integration -v

test-e2e:
	poetry run pytest tests/e2e -v

# ===== Code Quality =====

lint:
	poetry run ruff check src tests
	poetry run mypy src

format:
	poetry run black src tests
	poetry run ruff check src tests --fix

pre-commit:
	poetry run pre-commit run --all-files

# ===== Docker =====

docker-up:
	docker-compose -f infrastructure/docker/docker-compose.yml up -d

docker-down:
	docker-compose -f infrastructure/docker/docker-compose.yml down

docker-logs:
	docker-compose -f infrastructure/docker/docker-compose.yml logs -f

build:
	docker-compose -f infrastructure/docker/docker-compose.yml build

# ===== Database =====

migrate:
	poetry run alembic upgrade head

migrate-down:
	poetry run alembic downgrade -1

migrate-new:
	@read -p "Migration message: " msg; \
	poetry run alembic revision --autogenerate -m "$$msg"

seed:
	poetry run python scripts/seed_data.py

# ===== dbt =====

dbt-run:
	cd dbt && poetry run dbt run --profiles-dir .

dbt-test:
	cd dbt && poetry run dbt test --profiles-dir .

dbt-docs:
	cd dbt && poetry run dbt docs generate --profiles-dir .
	cd dbt && poetry run dbt docs serve --profiles-dir .

dbt-fresh:
	cd dbt && poetry run dbt run --full-refresh --profiles-dir .

# ===== Airflow =====

airflow-init:
	poetry run airflow db init
	poetry run airflow users create --username admin --password admin --firstname Admin --lastname User --role Admin --email admin@example.com

airflow-web:
	poetry run airflow webserver --port 8080

airflow-scheduler:
	poetry run airflow scheduler

# ===== Cleanup =====

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf htmlcov .coverage coverage.xml 2>/dev/null || true

# ===== Installation =====

install:
	poetry install --with dbt,streamlit,dev,test

install-prod:
	poetry install --only main,dbt
