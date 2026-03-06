import pytest
import tempfile
from pathlib import Path
import json
from typing import Generator


@pytest.fixture
def temp_repo() -> Generator[Path, None, None]:
    """Create a temporary repository with sample code and docs."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir)
        
        # Create sample Python file
        (repo_path / "calculator.py").write_text("""
def add(a, b):
    '''Add two numbers together.'''
    return a + b

def subtract(x, y):
    # No docstring!
    return x - y

def multiply(a, b):
    '''Multiply two numbers.
    
    Args:
        a: First number
        b: Second number
    
    Returns:
        The product
    '''
    return a * b

def divide(x, y):
    '''Divide two numbers. Returns integer result.'''
    return int(x / y)  # ⚠️ Can crash with ZeroDivisionError
""")
        
        # Create documentation
        (repo_path / "README.md").write_text("""
# Calculator Module

## add(a, b)
Adds two numbers together.

## subtract(x, y)
Subtracts y from x.

## multiply(a, b)
Multiplies two numbers.

## divide(x, y)
Performs integer division.
Result is always rounded down.
NOTE: Only use with non-zero values!
""")
        
        # Create another module
        (repo_path / "utils.py").write_text("""
def is_prime(n):
    '''Check if a number is prime.'''
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True

def factorial(n):
    if n < 0:
        raise ValueError("Negative factorial")
    if n == 0 or n == 1:
        return 1
    return n * factorial(n - 1)
""")
        
        # Create docs for utils
        (repo_path / "UTILS.md").write_text("""
# Utility Functions

## is_prime(n)
Check if number is prime. Different algorithm used internally.

## factorial(n)
Compute factorial of n.
""")
        
        yield repo_path


@pytest.fixture
def temp_code_only() -> Generator[Path, None, None]:
    """Repository with only code files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir)
        (repo_path / "code.py").write_text("""
def hello():
    return "hello"
""")
        yield repo_path


@pytest.fixture
def temp_docs_only() -> Generator[Path, None, None]:
    """Repository with only documentation files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir)
        (repo_path / "README.md").write_text("# Documentation")
        yield repo_path


@pytest.fixture
def temp_empty() -> Generator[Path, None, None]:
    """Empty repository."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def invalid_python_file() -> Generator[Path, None, None]:
    """File with syntax errors."""
    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir)
        (repo_path / "broken.py").write_text("""
def invalid(
    return "missing paren"
""")
        yield repo_path


@pytest.fixture
def mock_groq_response():
    """Mock Groq API response."""
    return {
        "drifts": [
            {
                "function": "divide",
                "file": "calculator.py",
                "doc_file": "README.md",
                "issue": "Docs say integer division, code can return decimals",
                "severity": "High"
            }
        ]
    }


@pytest.fixture
def sample_functions():
    """Sample function list."""
    return [
        {
            "name": "add",
            "file": "calculator.py",
            "params": ["a", "b"],
            "docstring": "Add two numbers",
            "has_doc": True,
            "start_line": 1
        },
        {
            "name": "subtract",
            "file": "calculator.py",
            "params": ["x", "y"],
            "docstring": None,
            "has_doc": False,
            "start_line": 5
        }
    ]


@pytest.fixture
def sample_code_files():
    """Sample code file contents."""
    return {
        "calculator.py": "def add(a, b):\n    return a + b",
        "utils.py": "def multiply(x, y):\n    return x * y"
    }


@pytest.fixture
def sample_doc_files():
    """Sample documentation file contents."""
    return {
        "README.md": "# API\n## add(a,b)\nAdds two numbers",
        "DOCS.md": "# Utils\n## multiply(x,y)\nMultiplies numbers"
    }
