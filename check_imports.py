#!/usr/bin/env python3
"""Check imports."""

try:
    import langgraph
    print("langgraph: OK")
except ImportError as e:
    print(f"langgraph: MISSING - {e}")

try:
    import fastapi
    print("fastapi: OK")
except ImportError as e:
    print(f"fastapi: MISSING - {e}")

try:
    import uvicorn
    print("uvicorn: OK")
except ImportError as e:
    print(f"uvicorn: MISSING - {e}")

try:
    from agents.orchestrator import run_full_analysis
    print("orchestrator: OK")
except ImportError as e:
    print(f"orchestrator: MISSING - {e}")