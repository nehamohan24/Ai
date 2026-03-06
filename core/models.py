from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class FunctionInfo(BaseModel):
    name: str
    file: str
    params: list[str] = []
    docstring: Optional[str] = None
    has_doc: bool = False
    drifted: bool = False
    start_line: int = 0


class DriftItem(BaseModel):
    function: str
    file: str
    doc_file: Optional[str] = None
    issue: str
    severity: str = "Medium"  # Low | Medium | High


class SafetyIssue(BaseModel):
    name: str
    file: str
    reason: str
    severity: str = "MEDIUM"  # HIGH | MEDIUM


class AuditEntry(BaseModel):
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    agent: str
    action: str
    target: str
    decision: str = "Pending"   # Pending | Approved | Rejected | Blocked
    human_override: bool = False
    notes: Optional[str] = None


class AnalysisResult(BaseModel):
    repo_name: str
    language: str
    total_files: int
    doc_coverage: int
    drift_score: str
    drift_count: int
    functions: list[FunctionInfo] = []
    drifts: list[DriftItem] = []
    safety_issues: list[SafetyIssue] = []
    summary: str = ""
    doc_vs_code_summary: str = ""


class QueryRequest(BaseModel):
    question: str
    history: list[dict] = []


class QueryResponse(BaseModel):
    answer: str
    sources: list[str] = []