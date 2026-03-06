from fastapi import APIRouter, UploadFile, File, Form
from typing import List
import os, shutil, tempfile
from agents.orchestrator import run_full_analysis
from rag.vector_store import index_documents

router = APIRouter()

@router.post("/analyze")
async def analyze_repo(
    repo_path: str = Form(None),
    files: List[UploadFile] = File(default=[])
):
    """Analyze a local repo path OR uploaded files."""
    if files:
        # Save uploaded files to temp dir
        tmp = tempfile.mkdtemp()
        for f in files:
            dest = os.path.join(tmp, f.filename)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as out:
                shutil.copyfileobj(f.file, out)
        repo_path = tmp

    if not repo_path or not os.path.exists(repo_path):
        return {"error": "Invalid repo path"}

    state = run_full_analysis(repo_path)
    # Index everything into ChromaDB for RAG
    all_files = {**state.get("code_files", {}), **state.get("doc_files", {})}
    index_documents(all_files)

    return {
        "result": state.get("result", {}),
        "knowledge_graph": state.get("knowledge_graph", {}),
        "test_stubs": state.get("test_stubs", []),
        "audit_log": state.get("audit_log", []),
    }

