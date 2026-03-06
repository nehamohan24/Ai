#!/usr/bin/env python3
"""Test basic parsing without orchestrator."""

import tempfile
import os
from ingestion.code_parser import parse_repo, get_file_contents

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

# Test parsing
print("\nTesting code parsing...")
functions = parse_repo(tmp)
code_files = get_file_contents(tmp, extensions=(".py",))

print(f"Functions found: {len(functions)}")
for func in functions:
    print(f"  - {func.name} in {func.file}")

print(f"Code files found: {len(code_files)}")
for path in code_files.keys():
    print(f"  - {os.path.basename(path)}")

# Test doc loading
from ingestion.pdf_reader import load_doc_files
doc_paths = []
for root, _, files in os.walk(tmp):
    for f in files:
        if f.endswith(('.md', '.txt')):
            doc_paths.append(os.path.join(root, f))

docs = load_doc_files(doc_paths)
print(f"Doc files found: {len(docs)}")
for path in docs.keys():
    print(f"  - {os.path.basename(path)}")