"""
LangGraph multi-agent orchestrator.
Runs: CodeAgent → DocAgent → SyncAgent → GraphAgent → TestAgent → SafetyAgent
"""
import json
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
import operator

from agents.code_agent import CodeAgent
from agents.doc_agent import DocAgent
from agents.sync_agent import SyncAgent
from agents.graph_agent import GraphAgent
from agents.test_agent import TestAgent
from agents.safety_agent import SafetyAgent
from agents.reviewer_agent import ReviewerAgent
from core.models import AnalysisResult
from graph.knowledge_graph import KnowledgeGraph


# ── Shared state passed between agents ────────────────────────
class PipelineState(TypedDict):
    repo_path: str
    code_files: dict          # {filepath: content}
    doc_files: dict           # {filepath: content}
    functions: list           # FunctionInfo list
    classes: list             # Class list
    imports: list             # Import list
    drifts: list              # DriftItem list
    safety_issues: list       # SafetyIssue list
    test_stubs: list          # generated test strings
    knowledge_graph: dict     # serialized graph
    audit_log: Annotated[list, operator.add]
    result: dict              # final AnalysisResult dict


# ── Node wrappers ──────────────────────────────────────────────
def run_code_agent(state: PipelineState) -> PipelineState:
    agent = CodeAgent()
    functions, code_files = agent.run(state["repo_path"])
    print(f"[Orchestrator] CodeAgent found {len(functions)} functions in {len(code_files)} files")
    return {
        **state,
        "functions": [f.model_dump() for f in functions],
        "code_files": code_files,
        "classes": [],
        "imports": [],
        "audit_log": [{"agent": "CodeAgent", "action": f"Parsed {len(functions)} functions", "decision": "Done"}],
    }

def run_doc_agent(state: PipelineState) -> PipelineState:
    agent = DocAgent()
    doc_files = agent.run(state["repo_path"])
    print(f"[Orchestrator] DocAgent found {len(doc_files)} doc files")
    return {
        **state,
        "doc_files": doc_files,
        "audit_log": [{"agent": "DocAgent", "action": f"Loaded {len(doc_files)} doc files", "decision": "Done"}],
    }

def run_sync_agent(state: PipelineState) -> PipelineState:
    agent = SyncAgent()
    drifts = agent.run(state["functions"], state["code_files"], state["doc_files"])
    return {
        **state,
        "drifts": [d.model_dump() for d in drifts],
        "audit_log": [{"agent": "SyncAgent", "action": f"Detected {len(drifts)} drifts", "decision": "Done"}],
    }

def run_graph_agent(state: PipelineState) -> PipelineState:
    agent = GraphAgent()
    kg = agent.run(state["code_files"], state["functions"], state["doc_files"])
    return {
        **state,
        "knowledge_graph": kg.to_dict(),
        "audit_log": [{"agent": "GraphAgent", "action": f"Built graph: {kg.summary_stats()}", "decision": "Done"}],
    }

def run_test_agent(state: PipelineState) -> PipelineState:
    agent = TestAgent()
    stubs = agent.run(state["functions"], state["drifts"])
    return {
        **state,
        "test_stubs": stubs,
        "audit_log": [{"agent": "TestAgent", "action": f"Generated {len(stubs)} test stubs", "decision": "Done"}],
    }

def run_safety_agent(state: PipelineState) -> PipelineState:
    agent = SafetyAgent()
    issues = agent.run(state["code_files"])
    return {
        **state,
        "safety_issues": [i.model_dump() for i in issues],
        "audit_log": [{"agent": "SafetyAgent", "action": f"Found {len(issues)} safety issues", "decision": "Done"}],
    }

def run_reviewer(state: PipelineState) -> PipelineState:
    agent = ReviewerAgent()
    result = agent.compile_result(state)
    return {
        **state,
        "result": result.model_dump(),
        "audit_log": [{"agent": "ReviewerAgent", "action": "Compiled final report", "decision": "Approved"}],
    }


# ── Build LangGraph pipeline ───────────────────────────────────
def build_pipeline() -> StateGraph:
    g = StateGraph(PipelineState)
    g.add_node("code_agent",    run_code_agent)
    g.add_node("doc_agent",     run_doc_agent)
    g.add_node("sync_agent",    run_sync_agent)
    g.add_node("graph_agent",   run_graph_agent)
    g.add_node("test_agent",    run_test_agent)
    g.add_node("safety_agent",  run_safety_agent)
    g.add_node("reviewer",      run_reviewer)

    g.set_entry_point("code_agent")
    g.add_edge("code_agent",   "doc_agent")
    g.add_edge("doc_agent",    "sync_agent")
    g.add_edge("sync_agent",   "graph_agent")
    g.add_edge("graph_agent",  "test_agent")
    g.add_edge("test_agent",   "safety_agent")
    g.add_edge("safety_agent", "reviewer")
    g.add_edge("reviewer",     END)

    return g.compile()


def run_full_analysis(repo_path: str) -> dict:
    pipeline = build_pipeline()
    initial_state = PipelineState(
        repo_path=repo_path,
        code_files={}, doc_files={}, functions=[],
        drifts=[], safety_issues=[], test_stubs=[],
        knowledge_graph={}, audit_log=[], result={}
    )
    final_state = pipeline.invoke(initial_state)
    return final_state