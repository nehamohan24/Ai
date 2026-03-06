import json
from core.models import AnalysisResult, FunctionInfo, DriftItem, SafetyIssue

REVIEW_SYSTEM = """You are a senior engineering reviewer summarizing a code analysis.
Given the analysis data, return JSON:
{"summary": "2-3 sentence overall health summary",
 "doc_vs_code_summary": "2-3 sentences comparing what docs say vs what code does",
 "drift_score": "Low|Medium|High",
 "doc_coverage": <0-100 int>}"""

class ReviewerAgent:
    def compile_result(self, state: dict) -> AnalysisResult:
        functions = [FunctionInfo(**f) for f in state.get("functions", [])]
        drifts    = [DriftItem(**d)    for d in state.get("drifts", [])]
        safety    = [SafetyIssue(**s)  for s in state.get("safety_issues", [])]

        try:
            from core.groq_client import chat_json
            prompt = json.dumps({
                "function_count": len(functions),
                "undocumented": sum(1 for f in functions if not f.has_doc),
                "drift_count": len(drifts),
                "safety_count": len(safety),
                "drifts": [d.model_dump() for d in drifts[:5]],
            })
            full_prompt = f"{REVIEW_SYSTEM}\n\n{prompt}"
            raw  = chat_json([{"role": "user", "content": full_prompt}])
            meta = json.loads(raw)
        except Exception as e:
            print(f"[ReviewerAgent] Groq API unavailable ({e}), using default metadata")
            meta = {
                "summary": f"Found {len(functions)} functions, {len(drifts)} drifts, {len(safety)} safety issues.",
                "doc_vs_code_summary": "Unable to analyze documentation coverage due to API unavailability.",
                "drift_score": "Unknown",
                "doc_coverage": 0
            }

        import os
        code_files = state.get("code_files", {})
        doc_files  = state.get("doc_files",  {})

        return AnalysisResult(
            repo_name=os.path.basename(state.get("repo_path", "repo")),
            language="Python",
            total_files=len(code_files),
            doc_coverage=meta.get("doc_coverage", 0),
            drift_score=meta.get("drift_score", "Unknown"),
            drift_count=len(drifts),
            functions=functions,
            drifts=drifts,
            safety_issues=safety,
            summary=meta.get("summary", ""),
            doc_vs_code_summary=meta.get("doc_vs_code_summary", ""),
        )