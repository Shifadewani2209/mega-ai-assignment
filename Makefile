.PHONY: help install dev test lint format clean docker-build docker-up docker-down init-db seed-db run eval

help:
	@echo "Mega AI Orchestration Platform - Development Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install         Install dependencies"
	@echo "  make dev             Install dev dependencies"
	@echo "  make init-db         Initialize database"
	@echo "  make seed-db         Seed database with sample data"
	@echo ""
	@echo "Development:"
	@echo "  make run             Run local API server"
	@echo "  make test            Run test suite"
	@echo "  make test-fast       Run fast tests only"
	@echo "  make lint            Lint code with ruff"
	@echo "  make format          Format code with black"
	@echo "  make clean           Clean temp files"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build    Build Docker image"
	@echo "  make docker-up       Start Docker containers"
	@echo "  make docker-down     Stop Docker containers"
	@echo "  make docker-logs     Stream Docker logs"
	@echo ""
	@echo "Evaluation & Monitoring:"
	@echo "  make eval            Run evaluation harness"
	@echo "  make eval-watch      Watch evaluation results"
	@echo "  make metrics         View Prometheus metrics"

install:
	pip install -e .

dev:
	pip install -e ".[dev]"

init-db:
	python scripts/init_app.py

seed-db:
	python scripts/generate_sample_data.py

run:
	python main.py

test:
	pytest tests/ -v --cov=src

test-fast:
	pytest tests/ -v -m "not slow"

lint:
	ruff check src/ tests/
	mypy src/

format:
	black src/ tests/ *.py

clean:
	rm -rf __pycache__ .pytest_cache .coverage htmlcov build dist *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete

docker-build:
	docker compose build

docker-up:
	docker compose up -d
	@echo ""
	@echo "Services started:"
	@echo "  API: http://localhost:8000"
	@echo "  Logs: http://localhost:9999"
	@echo "  PostgreSQL: localhost:5432"
	@echo "  Redis: localhost:6379"

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

docker-ps:
	docker compose ps

eval:
	python run_evaluations.py

eval-watch:
	watch -n 5 'curl -s http://localhost:8000/eval/latest | jq .'

metrics:
	open http://localhost:9090

# Install pre-commit hooks
pre-commit:
	pre-commit install
	pre-commit run --all-files

# Show project structure
show-structure:
	tree -I '__pycache__|*.pyc|venv|.git' -L 3

# Quick check before commit
check: lint test
	@echo "All checks passed!"
