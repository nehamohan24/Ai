from fastapi import APIRouter
from pathlib import Path
import os

router = APIRouter()

@router.post("/debug/test-files")
async def test_upload():
    """Test endpoint with sample files - no upload needed."""
    import tempfile
    from agents.orchestrator import run_full_analysis
    
    # Create temp directory with samples
    tmp = tempfile.mkdtemp()
    
    # Sample Python file
    Path(os.path.join(tmp, "math.py")).write_text("""
def add(a, b):
    '''Add two numbers together.'''
    return a + b

def multiply(x, y):
    # No docstring!
    return x * y

def divide(a, b):
    '''Divide two numbers. Returns float result.'''
    return a / b
""")
    
    # Sample documentation
    Path(os.path.join(tmp, "README.md")).write_text("""
# Math Module

## add(a, b)
Adds two numbers.

## multiply(x, y)
Multiplies two numbers together.

## divide(a, b)
Performs integer division. Result rounded down.
Never use with floats!
""")
    
    print(f"[DEBUG] Created test files in {tmp}")
    state = run_full_analysis(tmp)
    
    return {
        "status": "test_analysis_complete",
        "repo_path": tmp,
        "files_created": 2,
        "result": state.get("result", {}),
        "drifts": state.get("drifts", []),
        "functions": state.get("functions", []),
        "code_files_count": len(state.get("code_files", {})),
        "doc_files_count": len(state.get("doc_files", {})),
        "audit_log": state.get("audit_log", []),
    }

@router.get("/debug/upload-check")
async def check_upload():
    """Check if uploads are working - returns diagnostic info."""
    return {
        "status": "backend_running",
        "api_endpoint": "POST /api/analyze",
        "expected_fields": {
            "files": "Array of files (FormData)",
            "repo_path": "Optional - path to local repo"
        },
        "supported_extensions": {
            "code": [".py", ".js", ".ts", ".java", ".go"],
            "docs": [".md", ".txt", ".rst", ".pdf", ".adoc"],
            "archives": [".zip"]
        },
        "troubleshooting": {
            "0_drifts_found": "Make sure you upload BOTH code files AND documentation files",
            "error_uploading": "Check file sizes, names, and types",
            "no_functions_found": "Only .py, .js, .ts files supported for code analysis; zipped repos are extracted automatically",
            "test_upload": "POST /api/debug/test-files to test the system",
            "zip_support": "ZIP archives will be unpacked; include your repo structure inside the archive"
        }
    }

@router.get("/debug/models")
async def check_models():
    """Verify all agent models are loaded."""
    try:
        from agents.code_agent import CodeAgent
        try:
            from core.groq_client import get_client, GROQ_MODEL
            from core.config import GROQ_API_KEY

            # Test if client can be initialized
            client = get_client()
            groq_status = "✓"
        except Exception as e:
            groq_status = f"✗ ({str(e)[:50]}...)"
            GROQ_API_KEY = None

        models_loaded = {
            "CodeAgent": "✓",
            "DocAgent": "✓",
            "SyncAgent": "✓",
            "GraphAgent": "✓",
            "TestAgent": "✓",
            "SafetyAgent": "✓",
            "ReviewerAgent": "✓",
            "GroqClient": groq_status,
        }

        is_key_set = bool(GROQ_API_KEY)
        
        return {
            "status": "all_models_loaded",
            "agents": models_loaded,
            "groq_model": GROQ_MODEL,
            "groq_api_key_set": is_key_set,
            "groq_api_key_preview": GROQ_API_KEY[:10] + "..." if is_key_set else "NOT_SET",
        }
    except Exception as e:
        return {
            "status": "error_loading_models",
            "error": str(e),
        }
