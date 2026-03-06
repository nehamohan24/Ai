#!/usr/bin/env python3
"""Test file upload exactly like the frontend does."""

import requests
import os

# Create actual test files in current directory
print("Creating test files...")

py_content = '''def hello(name: str) -> str:
    """Say hello to someone."""
    return f"Hello, {name}!"

class Calculator:
    def add(self, a: int, b: int) -> int:
        """Add two numbers."""
        return a + b
        
    def multiply(self, a: int, b: int) -> int:
        return a * b
'''

md_content = '''# Calculator

A simple calculator utility.

## Functions

### hello(name: str)
Says hello to a person.

### Calculator.add(a, b)
Adds two numbers.

### Calculator.multiply(a, b)
Multiplies two numbers.
'''

# Write to actual files
with open('test_sample.py', 'w') as f:
    f.write(py_content)

with open('test_sample.md', 'w') as f:
    f.write(md_content)

print("Files created: test_sample.py, test_sample.md")

# Try uploading like the frontend
try:
    print("\nUploading files like frontend does...")
    
    with open('test_sample.py', 'rb') as pf, open('test_sample.md', 'rb') as mf:
        files = [
            ('files', ('test_sample.py', pf, 'text/plain')),
            ('files', ('test_sample.md', mf, 'text/markdown'))
        ]
        
        response = requests.post(
            'http://localhost:8000/api/analyze',
            files=files,
            timeout=60
        )
    
    print(f"Response status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        result = data.get('result', {})
        
        print(f"\n✅ Analysis Results:")
        print(f"  Repository: {result.get('repo_name', 'Unknown')}")
        print(f"  Functions: {len(result.get('functions', []))}")
        print(f"  Drifts: {result.get('drift_count', 0)}")
        print(f"  Files: {result.get('total_files', 0)}")
        
        if result.get('functions'):
            print(f"\n  Found functions:")
            for func in result['functions'][:5]:
                print(f"    - {func['name']}")
    else:
        print(f"Error: {response.text}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

# Clean up
os.unlink('test_sample.py')
os.unlink('test_sample.md')
print("\nCleaned up test files")