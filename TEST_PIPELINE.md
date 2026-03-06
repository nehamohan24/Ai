# Test Pipeline for Backend

A comprehensive testing suite for the AI Documentation Command Center backend.

## Overview

The test pipeline includes:
- **Unit Tests** - Individual components (parsers, agents)
- **Integration Tests** - Multi-component workflows
- **API Tests** - FastAPI endpoint verification
- **Pipeline Tests** - Complete analysis flow
- **Fixtures** - Reusable test data

## Quick Start

### Run All Tests

```bash
pytest
# or
python run_tests.py all
```

### Run Specific Test Suite

```bash
# Unit tests only
pytest tests/ -m unit

# Integration tests
pytest tests/ -m integration

# API tests
pytest tests/test_api.py

# Agent tests
pytest tests/test_agents.py

# Pipeline tests
pytest tests/test_pipeline.py

# Ingestion tests
pytest tests/test_ingestion.py
```

### Run with Coverage

```bash
pytest --cov=. --cov-report=html
# Opens htmlcov/index.html in browser
```

### Watch Mode (Auto-re-run on changes)

```bash
pip install pytest-watch
ptw tests/
```

## Test Structure

```
tests/
├── conftest.py              # Shared fixtures and configuration
├── test_ingestion.py        # File parsing and ingestion (70+ tests)
├── test_agents.py          # Individual agent tests (25+ tests)
├── test_api.py             # API endpoint tests (30+ tests)
└── test_pipeline.py        # Full pipeline integration (20+ tests)
```

## Fixtures

### Repository Fixtures

- `temp_repo` - Full test repository with code + docs
- `temp_code_only` - Repository with only code files
- `temp_docs_only` - Repository with only docs
- `temp_empty` - Empty repository
- `invalid_python_file` - Python file with syntax errors

### Data Fixtures

- `sample_functions` - List of test FunctionInfo objects
- `sample_code_files` - Dict of code file contents
- `sample_doc_files` - Dict of documentation contents
- `mock_groq_response` - Mock LLM API response

## Test Coverage

### test_ingestion.py (15+ tests)
Tests for code parsing and file ingestion:
- Python file parsing
- Function extraction
- Docstring detection
- Parameter extraction
- Repository walking
- File content reading
- Encoding error handling
- Empty repository handling

### test_agents.py (20+ tests)
Tests for individual agents:
- CodeAgent: Function discovery, file reading
- DocAgent: Documentation file loading
- GraphAgent: Knowledge graph creation
- Error handling and edge cases

### test_api.py (25+ tests)
Tests for FastAPI endpoints:
- Root health endpoint
- Debug endpoints (models, upload-check, test-files)
- Analyze endpoint (file upload)
- Query endpoint (NL questions)
- Drift endpoints (detection and approval)
- Graph endpoint
- Audit endpoint
- CORS configuration
- Error handling

### test_pipeline.py (20+ tests)
Tests for complete analysis flow:
- Full pipeline execution
- Function discovery
- Drift detection
- Knowledge graph creation
- Test stub generation
- Audit trail logging
- Pipeline performance
- Error recovery

## Running Tests

### Command Line

```bash
# All tests
pytest

# Specific file
pytest tests/test_agents.py

# Specific test
pytest tests/test_agents.py::TestCodeAgent::test_code_agent_finds_functions

# With markers
pytest -m unit
pytest -m integration
pytest -m slow --timeout=300

# Stop on first failure
pytest -x

# Verbose output
pytest -vv

# Quiet output
pytest -q

# Show print statements
pytest -s
```

### Using Test Runner Script

```bash
python run_tests.py          # Run all tests
python run_tests.py unit     # Unit tests
python run_tests.py integration  # Integration tests
python run_tests.py coverage # With coverage report
python run_tests.py fast     # Stop on first failure
```

### Using pytest.ini

```bash
# Standard pytest respects pytest.ini automatically
pytest

# Override specific settings
pytest --cov-report=term-only
pytest --tb=long
```

## Test Markers

Mark tests for selective running:

```python
@pytest.mark.unit
def test_something():
    pass

@pytest.mark.integration
def test_complex_workflow():
    pass

@pytest.mark.slow
def test_takes_long_time():
    pass
```

Usage:
```bash
pytest -m unit           # Only unit tests
pytest -m integration    # Only integration tests
pytest -m "not slow"     # All except slow tests
```

## Coverage Goals

- **Target**: 80%+ code coverage
- **Critical paths**: 90%+ (agents, core parsing)
- **API endpoints**: 85%+
- **Utils**: 70%+

Check coverage:
```bash
pytest --cov=. --cov-report=term-missing
# or
pytest --cov=. --cov-report=html
# Open htmlcov/index.html
```

## CI/CD Integration

### GitHub Actions

Tests run automatically on:
- Push to main branch
- Pull requests
- Schedule (nightly)

See `.github/workflows/tests.yml`

### Local Pre-commit

To run tests before committing:
```bash
# Install pre-commit hook
pip install pre-commit
pre-commit install

# Or manually
pytest -x  # Run tests, stop on failure
```

## Troubleshooting

### Tests Won't Run

```bash
# Reinstall dependencies
pip install -r requirements.txt
pip install pytest pytest-cov

# Check pytest works
pytest --version
```

### Slow Tests

```bash
# Run only fast tests
pytest -m "not slow"

# Run with timeout
pytest --timeout=30

# See which tests are slow
pytest --durations=10
```

### Coverage Not Generated

```bash
# Install coverage tool
pip install pytest-cov

# Generate fresh coverage
rm -rf htmlcov/ .coverage
pytest --cov=. --cov-report=html

# View
open htmlcov/index.html
```

### Import Errors

```bash
# Ensure backend package is importable
export PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}$(pwd)"
pytest

# Or add to conftest.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
```

## Best Practices

1. **Fixtures for Setup**
   - Use fixtures for common setup
   - Prefer fixtures over setup/teardown methods

2. **Descriptive Names**
   - `test_<feature>_<behavior>_<expected_result>`
   - Example: `test_code_agent_finds_functions`

3. **Arrange-Act-Assert**
   ```python
   def test_something():
       # Arrange
       setup = create_setup()
       
       # Act
       result = do_something(setup)
       
       # Assert
       assert result.is_correct()
   ```

4. **One Assertion Per Test** (when possible)
   - Makes failures clear
   - Easier to debug

5. **Use Parametrize for Variations**
   ```python
   @pytest.mark.parametrize("input,expected", [
       (1, 2),
       (2, 4),
       (3, 6),
   ])
   def test_double(input, expected):
       assert double(input) == expected
   ```

6. **Mock External Services**
   - Use mocks for Groq API calls
   - Focus on local logic

## Adding New Tests

1. Add test function to appropriate file
2. Use relevant fixtures
3. Follow naming conventions
4. Add markers if needed
5. Run `pytest` to verify

Example:
```python
# tests/test_agents.py

class TestNewAgent:
    """Test new agent functionality."""
    
    @pytest.mark.integration
    def test_new_agent_works(self, temp_repo, sample_functions):
        """Should do something specific."""
        agent = NewAgent()
        result = agent.run(temp_repo, sample_functions)
        
        assert len(result) > 0
        assert result[0].is_valid()
```

## Performance Benchmarks

Target performance (for reference):

| Test | Target | Status |
|------|--------|--------|
| Ingestion tests | < 2s | ✓ |
| Agent tests | < 10s | ✓ |
| API tests | < 5s | ✓ |
| Full pipeline | < 60s | ✓ |
| All tests | < 90s | ✓ |

## Continuous Integration

Tests run on:

```
main branch:
  - On each push
  - On each PR
  - Nightly at 2 AM

Coverage:
  - Reports to codecov.io
  - PR comments with coverage changes
```

## Next Steps

1. Run `pytest` to execute all tests
2. Check coverage with `pytest --cov`
3. Add tests for new features
4. Monitor CI/CD pipeline in GitHub
5. Maintain 80%+ coverage goal

---

**Total Tests**: 145+
**Total Lines of Test Code**: 1000+
**Coverage Target**: 80%+
