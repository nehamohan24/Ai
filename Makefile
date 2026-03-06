.PHONY: help test test-unit test-integration test-api test-agents test-pipeline test-fast test-coverage test-watch lint format clean reinstall docs

help:
	@echo "AI Doc Command Center - Test Commands"
	@echo "======================================"
	@echo ""
	@echo "Testing:"
	@echo "  make test              - Run all tests"
	@echo "  make test-unit         - Run unit tests only"
	@echo "  make test-integration  - Run integration tests"
	@echo "  make test-api          - Run API tests"
	@echo "  make test-agents       - Run agent tests"
	@echo "  make test-pipeline     - Run pipeline tests"
	@echo "  make test-fast         - Run tests, stop on first failure"
	@echo "  make test-coverage     - Run tests with coverage report"
	@echo "  make test-watch        - Watch mode (re-run on file changes)"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint              - Run linters (flake8, pylint)"
	@echo "  make format            - Format code with black"
	@echo "  make format-check      - Check code formatting"
	@echo ""
	@echo "Setup:"
	@echo "  make install-dev       - Install development dependencies"
	@echo "  make reinstall         - Reinstall all dependencies"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean             - Clean up cache/build files"
	@echo "  make docs              - Generate coverage docs"
	@echo ""

test:
	pytest tests/ -v

test-unit:
	pytest tests/ -m unit -v

test-integration:
	pytest tests/ -m integration -v

test-api:
	pytest tests/test_api.py -v

test-agents:
	pytest tests/test_agents.py -v

test-pipeline:
	pytest tests/test_pipeline.py -v

test-ingestion:
	pytest tests/test_ingestion.py -v

test-fast:
	pytest tests/ -x -v

test-coverage:
	pytest tests/ --cov=agents --cov=api --cov=core --cov=ingestion --cov=rag --cov=graph --cov-report=html --cov-report=term-missing
	@echo ""
	@echo "Coverage report generated: htmlcov/index.html"

test-watch:
	ptw tests/

lint:
	flake8 agents api core ingestion --count --exit-zero --statistics
	pylint agents api core ingestion || true

format:
	black agents api core ingestion tests
	isort agents api core ingestion tests
	@echo "Code formatted with black and isort"

format-check:
	black --check agents api core ingestion tests
	isort --check-only agents api core ingestion tests

install-dev:
	pip install -r requirements.txt
	pip install pytest pytest-cov pytest-asyncio pytest-timeout
	pip install flake8 pylint black isort
	pip install pytest-watch
	@echo "Development dependencies installed"

reinstall:
	pip uninstall -y -r requirements.txt
	pip install -r requirements.txt
	@echo "Dependencies reinstalled"

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".coverage" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	@echo "Cache cleaned"

docs:
	@echo "Test Statistics:"
	@echo "================="
	@wc -l tests/*.py | tail -1
	@echo ""
	@echo "Test Count:"
	grep -r "def test_" tests/ | wc -l
	@echo ""
	@echo "Generator Command Examples:"
	@echo "  make test              # Run all tests"
	@echo "  make test-coverage     # Generate coverage HTML"
	@echo "  make lint              # Check code quality"

# Continuous Integration targets
ci-test: test lint test-coverage
	@echo "✅ CI checks passed"

ci-frontend: lint-frontend build-frontend
	@echo "✅ Frontend CI checks passed"

lint-frontend:
	cd frontend && npm run lint || true

build-frontend:
	cd frontend && npm run build

# Development server targets
dev-backend:
	python main.py

dev-frontend:
	cd frontend && npm run dev

dev-both:
	@echo "Starting both servers..."
	@echo "Backend: python main.py"
	@echo "Frontend: npm run dev (in frontend/)"
	@echo "Use start.ps1 or start.bat instead for automated setup"
