import json

TEST_SYSTEM = """You are a Python test stub generator.
Given functions and drift issues, generate pytest test stubs.
Return JSON: {"tests": ["def test_xxx():\n    # test body\n    pass", ...]}
Generate up to 10 concise stubs."""

class TestAgent:
    def run(self, functions: list[dict], drifts: list[dict]) -> list[str]:
        if not functions:
            return []

        try:
            from core.groq_client import chat_json
            fn_names = [f["name"] for f in functions[:10]]
            drift_fns = [d["function"] for d in drifts[:5]]
            prompt = f"Functions: {fn_names}\nFunctions with drift (priority): {drift_fns}"
            full_prompt = f"{TEST_SYSTEM}\n\n{prompt}"
            raw = chat_json([{"role": "user", "content": full_prompt}])
            data = json.loads(raw)
            return data.get("tests", [])
        except Exception as e:
            print(f"[TestAgent] Groq API unavailable ({e}), returning empty test stubs")
            return []