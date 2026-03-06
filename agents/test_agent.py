import json
from core.groq_client import chat_json

TEST_SYSTEM = """You are a Python test stub generator.
Given functions and drift issues, generate pytest test stubs.
Return JSON: {"tests": ["def test_xxx():\n    # test body\n    pass", ...]}
Generate up to 10 concise stubs."""

class TestAgent:
    def run(self, functions: list[dict], drifts: list[dict]) -> list[str]:
        if not functions:
            return []
        fn_names = [f["name"] for f in functions[:10]]
        drift_fns = [d["function"] for d in drifts[:5]]
        prompt = f"Functions: {fn_names}\nFunctions with drift (priority): {drift_fns}"
        raw = chat_json([{"role": "user", "content": prompt}], system=TEST_SYSTEM)
        data = json.loads(raw)
        return data.get("tests", [])