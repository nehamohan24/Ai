# Test Configuration

# Python version
python_version = 3.9+

# Test framework
framework = pytest

# Required packages for testing
[test-dependencies]
pytest = "^7.0"
pytest-cov = "^4.0"
pytest-asyncio = "^0.20.0"
pytest-timeout = "^2.1.0"
httpx = "^0.23.0"  # For async HTTP testing

# Commands
[run-tests]
all = pytest
unit = pytest tests/ -m unit
integration = pytest tests/ -m integration
api = pytest tests/ -m api
agents = pytest tests/ -m agents
pipeline = pytest tests/ -m pipeline
coverage = pytest --cov=. --cov-report=html --cov-report=term
fast = pytest -x  # Stop on first failure
verbose = pytest -vv
watch = ptw  # pytest-watch
