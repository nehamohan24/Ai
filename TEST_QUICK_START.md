# 🧪 Test Pipeline Quick Start

## Install Test Dependencies

```bash
# Install from requirements.txt (includes test packages)
pip install -r requirements.txt

# Or install just testing tools
pip install pytest pytest-cov pytest-asyncio pytest-timeout
```

## Run Tests

### Using Make (Recommended)

```bash
make test              # All tests
make test-unit         # Unit tests only  
make test-integration  # Integration tests
make test-api          # API endpoint tests
make test-agents       # Agent tests
make test-pipeline     # Full pipeline tests
make test-coverage     # Generate coverage report
make test-watch        # Watch mode (auto-re-run)
```

### Using pytest Directly

```bash
pytest                          # All tests
pytest tests/test_agents.py    # Specific file
pytest -m unit                 # By marker
pytest -k "test_code_agent"    # By name pattern
pytest -x                      # Stop on first failure
pytest -v                      # Verbose output
pytest --cov=.                 # With coverage
```

### Using Python Script

```bash
python run_tests.py all        # All tests
python run_tests.py unit       # Unit tests
python run_tests.py coverage   # With coverage
python run_tests.py fast       # Stop on first failure
```

## What Each Test Suite Does

### Unit Tests (test_ingestion.py)
- Python file parsing
- Function extraction
- Docstring detection
- Directory walking
- Error handling

**Run:**
```bash
make test-ingestion
pytest tests/test_ingestion.py -v
```

### Agent Tests (test_agents.py)
- CodeAgent functionality
- DocAgent functionality  
- GraphAgent functionality
- Error handling

**Run:**
```bash
make test-agents
pytest tests/test_agents.py -v
```

### API Tests (test_api.py)
- Endpoint responses
- Error handling
- CORS configuration
- Request/response formats

**Run:**
```bash
make test-api
pytest tests/test_api.py -v
```

### Pipeline Tests (test_pipeline.py)
- Complete analysis flow
- Multi-agent coordination
- Data model validation
- Performance benchmarks

**Run:**
```bash
make test-pipeline
pytest tests/test_pipeline.py -v
```

## Coverage Report

```bash
# Generate HTML coverage report
make test-coverage

# View report (opens automatically on some systems)
open htmlcov/index.html          # macOS
start htmlcov/index.html         # Windows
xdg-open htmlcov/index.html      # Linux
```

Target: **80%+ code coverage**

## Code Quality

```bash
# Format code
make format

# Check formatting
make format-check

# Lint code
make lint
```

## Continuous Integration

Tests run automatically on:
- Push to main/develop branches
- Pull requests
- Nightly schedule (2 AM)

View results: GitHub Actions tab

## Tips

### Run Tests Faster

```bash
# Parallel execution
pytest -n auto

# Stop on first failure
make test-fast

# Only specific tests
pytest tests/test_api.py::TestAnalyzeEndpoint
```

### Debug Failed Tests

```bash
# Show full traceback
pytest --tb=long

# Show print statements
pytest -s

# Drop into debugger
pytest --pdb
```

### Watch Mode

```bash
# Auto-re-run tests on file changes
make test-watch

# Clear screen each run
ptw -c
```

## Typical Workflow

1. **Make changes to code**

2. **Run related tests**
   ```bash
   make test-agents  # If changed agent code
   make test-api     # If changed API code
   ```

3. **Check coverage**
   ```bash
   make test-coverage
   # View htmlcov/index.html
   ```

4. **Run all tests before committing**
   ```bash
   make test
   ```

5. **Push** - GitHub Actions runs CI

## Environment Setup

The pipeline depends on the Groq LLM for drift/test/safety/reviewer steps. Set your key in the environment
before starting the server or running tests:

```bash
export GROQ_API_KEY="your_real_key_here"   # macOS/Linux
setx GROQ_API_KEY "your_real_key_here"     # Windows (then restart shell)
```

If the variable is **not** set the code will still run, but the agents will use a built-in stub that
returns empty results (no drifts, tests, or safety issues). This allows you to "try the system"
without a key, but you won’t see any LLM‑generated analysis.

## Troubleshooting

**Tests fail with import errors:**
```bash
pip install -r requirements.txt
```

**Coverage not generated:**
```bash
pip install pytest-cov
make clean
make test-coverage
```

**Tests run slowly:**
```bash
make test-fast  # Stop on first failure
pytest -x       # Same thing
```

**Need specific test environment:**
```bash
# Python 3.9
python3.9 -m pytest

# Python 3.11
python3.11 -m pytest
```

---

**Next:** Check TEST_PIPELINE.md for detailed documentation
