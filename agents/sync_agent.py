import json
from core.models import FunctionInfo, DriftItem

SYNC_SYSTEM = """You are a documentation drift detector.
Given a list of functions and documentation files, identify inconsistencies.
Return a JSON object: {"drifts": [{"function":"name","file":"file","doc_file":"docfile","issue":"description","severity":"Low|Medium|High"}]}
Only return real drifts. Empty array if none found."""

class SyncAgent:
    def run(self, functions: list[dict], code_files: dict, doc_files: dict) -> list[DriftItem]:
        if not functions:
            return []

        try:
            from core.groq_client import chat_json
            fn_summary = "\n".join(f"- {f['name']}({', '.join(f['params'])}) in {f['file']} | has_doc={f['has_doc']}" for f in functions[:20])
            doc_summary = "\n\n".join(f"=== {k} ===\n{v[:800]}" for k, v in list(doc_files.items())[:5])
            prompt = f"FUNCTIONS:\n{fn_summary}\n\nDOCUMENTATION:\n{doc_summary}"
            full_prompt = f"{SYNC_SYSTEM}\n\n{prompt}"
            raw = chat_json([{"role": "user", "content": full_prompt}])
            data = json.loads(raw)
            return [DriftItem(**d) for d in data.get("drifts", [])]
        except Exception as e:
            print(f"[SyncAgent] Groq API unavailable ({e}), returning empty drifts")
            return []