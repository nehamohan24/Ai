import json
from core.groq_client import chat_json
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

        prompt = json.dumps({
            "function_count": len(functions),
            "undocumented": sum(1 for f in functions if not f.has_doc),
            "drift_count": len(drifts),
            "safety_count": len(safety),
            "drifts": [d.model_dump() for d in drifts[:5]],
        })
        raw  = chat_json([{"role": "user", "content": prompt}], system=REVIEW_SYSTEM)
        meta = json.loads(raw)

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