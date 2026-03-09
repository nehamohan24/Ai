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
    try:
        if files:
            # Save uploaded files to temp dir
            tmp = tempfile.mkdtemp()
            print(f"[ANALYZE] Created temp dir: {tmp}")
            
            saved_files = []
            for f in files:
                dest = os.path.join(tmp, f.filename)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "wb") as out:
                    content = await f.read()
                    out.write(content)
                saved_files.append(dest)
                print(f"[ANALYZE] Saved file: {f.filename} ({len(content)} bytes) → {dest}")
            
            print(f"[ANALYZE] Total files saved: {len(saved_files)}")
            
            # List what's in the directory
            for root, dirs, filenames in os.walk(tmp):
                print(f"[ANALYZE] Directory {root}: {filenames}")
            
            # If any zip archives were uploaded, extract them in-place
            import zipfile
            for root, _, filenames in os.walk(tmp):
                for fname in filenames:
                    if fname.lower().endswith(".zip"):
                        archive = os.path.join(root, fname)
                        try:
                            print(f"[ANALYZE] Extracting ZIP: {archive}")
                            with zipfile.ZipFile(archive, "r") as zf:
                                zf.extractall(root)
                                print(f"[ANALYZE] Extracted {len(zf.namelist())} files")
                        except zipfile.BadZipFile:
                            print(f"[ANALYZE] Bad ZIP file: {archive}")
            
            repo_path = tmp

        if not repo_path or not os.path.exists(repo_path):
            print(f"[ANALYZE] Invalid repo path: {repo_path}")
            return {"error": "Invalid repo path"}

        print(f"[ANALYZE] Starting analysis of: {repo_path}")
        state = run_full_analysis(repo_path)
        
        print(f"[ANALYZE] Analysis complete:")
        print(f"  - Functions: {len(state.get('functions', []))}")
        print(f"  - Code files: {len(state.get('code_files', {}))}")
        print(f"  - Doc files: {len(state.get('doc_files', {}))}")
        print(f"  - Drifts: {len(state.get('drifts', []))}")
        
        # Index everything into ChromaDB for RAG
        all_files = {**state.get("code_files", {}), **state.get("doc_files", {})}
        index_documents(all_files)

        # Update global graph for /graph endpoint
        from api.routes.graph import _last_graph
        _last_graph.clear()
        _last_graph.update(state.get("knowledge_graph", {}))

        return {
            "result": state.get("result", {}),
            "knowledge_graph": state.get("knowledge_graph", {}),
            "test_stubs": state.get("test_stubs", []),
            "audit_log": state.get("audit_log", []),
        }
    
    except Exception as e:
        print(f"[ANALYZE] ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": f"Analysis failed: {str(e)}"}

