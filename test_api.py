#!/usr/bin/env python3
"""Test the analysis API endpoint."""

import requests
import tempfile
import os

# Create test files
tmp = tempfile.mkdtemp()
print(f"Testing with temp directory: {tmp}")

with open(os.path.join(tmp, 'test.py'), 'w') as f:
    f.write('''def hello(name: str) -> str:
    """Say hello to someone."""
    return f"Hello, {name}!"

class Calculator:
    def add(self, a: int, b: int) -> int:
        return a + b
''')

with open(os.path.join(tmp, 'README.md'), 'w') as f:
    f.write('''# Test Project

This is a test project with some functions.

## Functions

- `hello(name)` - Says hello
- `Calculator.add(a, b)` - Adds two numbers
''')

print("Created test files")

# Test the API
try:
    print("Calling /api/analyze...")
    response = requests.post('http://localhost:8000/api/analyze',
                           data={'repo_path': tmp},  # Send as form data, not JSON
                           timeout=30)
    print('✅ Analysis API responding')
    print('Status:', response.status_code)

    data = response.json()
    result = data.get('result', {})

    print(f"Repository: {result.get('repo_name', 'Unknown')}")
    print(f"Language: {result.get('language', 'Unknown')}")
    print(f"Total files: {result.get('total_files', 0)}")
    print(f"Functions found: {len(result.get('functions', []))}")
    print(f"Drifts found: {result.get('drift_count', 0)}")
    print(f"Doc coverage: {result.get('doc_coverage', 0)}%")
    print(f"Drift score: {result.get('drift_score', 'Unknown')}")

    if result.get('functions'):
        print("\nFunctions:")
        for func in result['functions'][:3]:
            print(f"  - {func['name']} (has_doc: {func['has_doc']})")

    if result.get('drifts'):
        print("\nDrifts:")
        for drift in result['drifts'][:3]:
            print(f"  - {drift['function']}: {drift['issue'][:50]}...")

    print(f"\nKnowledge graph: {len(data.get('knowledge_graph', {}))} nodes")
    print(f"Test stubs: {len(data.get('test_stubs', []))} generated")
    print(f"Audit log: {len(data.get('audit_log', []))} entries")

except Exception as e:
    print('❌ Analysis API error:', str(e))
    import traceback
    traceback.print_exc()