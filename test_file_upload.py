#!/usr/bin/env python3
"""Test file upload to /api/analyze endpoint."""

import requests
import tempfile
import os

# Create test files
tmp = tempfile.mkdtemp()
print(f"Creating test files in: {tmp}")

# Create a Python file
py_content = '''def hello(name: str) -> str:
    """Say hello to someone."""
    return f"Hello, {name}!"

class Calculator:
    def add(self, a: int, b: int) -> int:
        return a + b
'''

# Create a markdown doc
md_content = '''# Test Project

This is a test project with some functions.

## Functions

- `hello(name)` - Says hello
- `Calculator.add(a, b)` - Adds two numbers
'''

py_file = os.path.join(tmp, 'test.py')
md_file = os.path.join(tmp, 'README.md')

with open(py_file, 'w') as f:
    f.write(py_content)

with open(md_file, 'w') as f:
    f.write(md_content)

print("Created files:")
print(f"  {py_file}")
print(f"  {md_file}")

# Test file upload
try:
    print("\nTesting file upload to /api/analyze...")

    # Create FormData-like request
    files = [
        ('files', ('test.py', open(py_file, 'rb'), 'text/plain')),
        ('files', ('README.md', open(md_file, 'rb'), 'text/markdown'))
    ]

    response = requests.post('http://localhost:8000/api/analyze',
                           files=files,
                           timeout=60)

    print('✅ File upload API responding')
    print('Status:', response.status_code)

    if response.status_code == 200:
        data = response.json()
        result = data.get('result', {})

        print(f"Repository: {result.get('repo_name', 'Unknown')}")
        print(f"Functions found: {len(result.get('functions', []))}")
        print(f"Drifts found: {result.get('drift_count', 0)}")
        print(f"Doc coverage: {result.get('doc_coverage', 0)}%")

        if result.get('functions'):
            print("\nFunctions:")
            for func in result['functions'][:3]:
                print(f"  - {func['name']} (has_doc: {func['has_doc']})")

        if result.get('drifts'):
            print("\nDrifts:")
            for drift in result['drifts'][:2]:
                print(f"  - {drift['function']}: {drift['issue'][:50]}...")

        print(f"\nKnowledge graph: {len(data.get('knowledge_graph', {}))} nodes")
        print(f"Audit log: {len(data.get('audit_log', []))} entries")
    else:
        print('❌ Error response:', response.text)

except Exception as e:
    print('❌ File upload API error:', str(e))
    import traceback
    traceback.print_exc()

# Clean up
try:
    os.unlink(py_file)
    os.unlink(md_file)
    os.rmdir(tmp)
except:
    pass