#!/usr/bin/env python3
"""Quick test of the analysis pipeline."""

import tempfile
import os
from agents.orchestrator import run_full_analysis

# Create a temp directory with test files
tmp = tempfile.mkdtemp()
print(f"Testing in: {tmp}")

# Create a Python file
with open(os.path.join(tmp, 'test.py'), 'w') as f:
    f.write('''def hello(name: str) -> str:
    """Say hello to someone."""
    return f"Hello, {name}!"

class Calculator:
    def add(self, a: int, b: int) -> int:
        return a + b
''')

# Create a markdown doc
with open(os.path.join(tmp, 'README.md'), 'w') as f:
    f.write('''# Test Project

This is a test project with some functions.

## Functions

- `hello(name)` - Says hello
- `Calculator.add(a, b)` - Adds two numbers
''')

print("Created test files:")
for root, dirs, files in os.walk(tmp):
    for f in files:
        print(f"  {f}")

# Run analysis
print("\nRunning analysis...")
result = run_full_analysis(tmp)

print("\nResults:")
print(f"Code files found: {len(result.get('code_files', {}))}")
print(f"Doc files found: {len(result.get('doc_files', {}))}")
print(f"Functions found: {len(result.get('functions', []))}")
print(f"Drifts found: {len(result.get('drifts', []))}")

if result.get('functions'):
    print("\nFunctions:")
    for func in result['functions'][:3]:  # Show first 3
        print(f"  - {func['name']} in {func['file']}")

if result.get('drifts'):
    print("\nDrifts:")
    for drift in result['drifts'][:3]:  # Show first 3
        print(f"  - {drift}")

print(f"\nAudit log: {len(result.get('audit_log', []))} entries")