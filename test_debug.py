#!/usr/bin/env python3
"""Test the debug test-files endpoint."""

import requests

try:
    print('Testing debug test-files endpoint...')
    response = requests.post('http://localhost:8000/api/debug/test-files', timeout=60)
    print('✅ Debug test-files API responding')
    print('Status:', response.status_code)

    data = response.json()
    result = data.get('result', {})
    print(f'Functions found: {len(result.get("functions", []))}')
    print(f'Drifts found: {result.get("drift_count", 0)}')
    print(f'Doc coverage: {result.get("doc_coverage", 0)}%')

    if result.get('functions'):
        print('\nSample functions:')
        for func in result['functions'][:2]:
            print(f"  - {func['name']} (has_doc: {func['has_doc']})")

    if result.get('drifts'):
        print('\nSample drifts:')
        for drift in result['drifts'][:2]:
            print(f"  - {drift['function']}: {drift['issue'][:50]}...")

except Exception as e:
    print('❌ Debug test-files API error:', str(e))
    import traceback
    traceback.print_exc()