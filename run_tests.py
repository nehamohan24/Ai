#!/usr/bin/env python3
"""
Test runner script with multiple test modes.
Usage: python run_tests.py [all|unit|integration|api|agents|pipeline|coverage|fast|watch]
"""
import subprocess
import sys


def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {' '.join(cmd)}")
    print('='*60 + "\n")
    
    result = subprocess.run(cmd)
    return result.returncode


# Test configurations
TESTS = {
    "unit": ["pytest", "tests/", "-m", "unit", "-v"],
    "integration": ["pytest", "tests/", "-m", "integration", "-v"],
    "api": ["pytest", "tests/test_api.py", "-v"],
    "agents": ["pytest", "tests/test_agents.py", "-v"],
    "pipeline": ["pytest", "tests/test_pipeline.py", "-v"],
    "ingestion": ["pytest", "tests/test_ingestion.py", "-v"],
    "all": ["pytest", "tests/", "-v"],
    "coverage": ["pytest", "--cov=.", "--cov-report=html", "--cov-report=term-missing"],
    "fast": ["pytest", "tests/", "-x", "-v"],  # Stop on first failure
    "watch": ["ptw", "tests/"],
}


def main():
    """Run tests."""
    if len(sys.argv) < 2:
        mode = "all"
    else:
        mode = sys.argv[1]
    
    if mode not in TESTS:
        print(f"Unknown test mode: {mode}")
        print(f"Available modes: {', '.join(TESTS.keys())}")
        sys.exit(1)
    
    cmd = TESTS[mode]
    description = f"{mode.upper()} tests"
    
    exit_code = run_command(cmd, description)
    
    if mode == "coverage":
        print("\n" + "="*60)
        print("Coverage report generated in htmlcov/index.html")
        print("="*60)
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
