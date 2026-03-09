from fastapi import APIRouter, HTTPException
from graph.knowledge_graph import KnowledgeGraph
import json

router = APIRouter()
_last_graph = {}

@router.get("/graph")
def get_graph():
    return _last_graph

@router.get("/graph/impact/{node_name}")
def get_impact(node_name: str):
    if not _last_graph:
        raise HTTPException(status_code=404, detail="No graph available")
    kg = KnowledgeGraph()
    kg.G = kg.G.__class__()  # Reconstruct from dict (simplified)
    # For simplicity, since we have the dict, compute impact directly
    nodes = _last_graph.get("nodes", [])
    edges = _last_graph.get("edges", [])
    node_data = next((n for n in nodes if n["id"] == node_name), None)
    if not node_data:
        raise HTTPException(status_code=404, detail="Node not found")
    predecessors = [e["from"] for e in edges if e["to"] == node_name]
    successors = [e["to"] for e in edges if e["from"] == node_name]
    risk = "High" if len(predecessors) > 3 else "Medium" if predecessors else "Low"
    return {
        "node": node_name,
        "depends_on": predecessors,
        "affects": successors,
        "risk": risk,
    }

@router.get("/graph/drift")
def detect_drift():
    if not _last_graph:
        raise HTTPException(status_code=404, detail="No graph available")
    nodes = _last_graph.get("nodes", [])
    drifted = []
    for n in nodes:
        if n.get("type") == "function":
            if not n.get("has_doc") or n.get("drifted"):
                drifted.append({
                    "function": n["id"],
                    "file": n.get("file"),
                    "issue": "No documentation" if not n.get("has_doc") else "Drifted"
                })
    return {"drifted": drifted}

@router.get("/graph/search")
def intelligent_search(query: str):
    if not _last_graph:
        raise HTTPException(status_code=404, detail="No graph available")
    nodes = _last_graph.get("nodes", [])
    results = []
    query_lower = query.lower()
    for n in nodes:
        if query_lower in n["id"].lower() or query_lower in json.dumps(n).lower():
            results.append(n)
    return {"results": results}