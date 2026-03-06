import json
from core.groq_client import chat_json
from core.models import FunctionInfo, DriftItem

SYNC_SYSTEM = """You are a documentation drift detector.
Given a list of functions and documentation files, identify inconsistencies.
Return a JSON object: {"drifts": [{"function":"name","file":"file","doc_file":"docfile","issue":"description","severity":"Low|Medium|High"}]}
Only return real drifts. Empty array if none found."""

class SyncAgent:
    def run(self, functions: list[dict], code_files: dict, doc_files: dict) -> list[DriftItem]:
        if not functions:
            return []
        fn_summary = "\n".join(f"- {f['name']}({', '.join(f['params'])}) in {f['file']} | has_doc={f['has_doc']}" for f in functions[:20])
        doc_summary = "\n\n".join(f"=== {k} ===\n{v[:800]}" for k, v in list(doc_files.items())[:5])
        prompt = f"FUNCTIONS:\n{fn_summary}\n\nDOCUMENTATION:\n{doc_summary}"
        raw = chat_json([{"role": "user", "content": prompt}], system=SYNC_SYSTEM)
        data = json.loads(raw)
        return [DriftItem(**d) for d in data.get("drifts", [])]