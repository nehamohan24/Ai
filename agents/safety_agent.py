import json
from core.groq_client import chat_json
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
        snippet = "\n\n".join(f"=== {k} ===\n{v[:1000]}" for k, v in list(code_files.items())[:6])
        raw = chat_json([{"role": "user", "content": snippet}], system=SAFETY_SYSTEM)
        data = json.loads(raw)
        return [SafetyIssue(**i) for i in data.get("issues", [])]