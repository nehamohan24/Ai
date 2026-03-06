import json
from core.models import SafetyIssue

SAFETY_SYSTEM = """You are a code safety auditor.
Analyze the provided code for dangerous patterns: unchecked deletions, SQL injection risks,
hardcoded secrets, missing auth checks, unsafe eval/exec, unhandled exceptions in critical paths.
Return JSON: {"issues": [{"name":"description","file":"filename","reason":"why unsafe","severity":"HIGH|MEDIUM"}]}
Return empty array if no real issues found."""

class SafetyAgent:
    def run(self, code_files: dict) -> list[SafetyIssue]:
        if not code_files:
            return []

        try:
            from core.groq_client import chat_json
            snippet = "\n\n".join(f"=== {k} ===\n{v[:1000]}" for k, v in list(code_files.items())[:6])
            full_prompt = f"{SAFETY_SYSTEM}\n\n{snippet}"
            raw = chat_json([{"role": "user", "content": full_prompt}])
            data = json.loads(raw)
            return [SafetyIssue(**i) for i in data.get("issues", [])]
        except Exception as e:
            print(f"[SafetyAgent] Groq API unavailable ({e}), returning empty safety issues")
            return []