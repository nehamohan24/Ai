"""
NetworkX-based knowledge graph.
Nodes: functions, files, doc sections.
Edges: calls, imports, documentation references.
"""
import ast
import networkx as nx
from pathlib import Path
from core.models import FunctionInfo


class KnowledgeGraph:
    def __init__(self):
        self.G = nx.DiGraph()

    def add_function(self, fn: FunctionInfo):
        self.G.add_node(fn.name, type="function", file=fn.file,
                        has_doc=fn.has_doc, drifted=fn.drifted)

    def add_file_node(self, filepath: str):
        name = Path(filepath).name
        self.G.add_node(name, type="file", path=filepath)

    def add_doc_node(self, doc_path: str):
        name = Path(doc_path).name
        self.G.add_node(name, type="doc", path=doc_path)

    def add_call_edge(self, caller: str, callee: str):
        self.G.add_edge(caller, callee, relation="calls")

    def add_doc_ref_edge(self, func_name: str, doc_name: str):
        self.G.add_edge(func_name, doc_name, relation="documented_in")

    def build_from_source(self, source_files: dict[str, str], functions: list[FunctionInfo]):
        """Build graph from parsed functions and their call relationships."""
        func_names = {f.name for f in functions}

        for fn in functions:
            self.add_function(fn)
            file_node = Path(fn.file).name
            self.add_file_node(fn.file)
            self.G.add_edge(file_node, fn.name, relation="contains")

        # Detect calls via AST
        for filepath, source in source_files.items():
            try:
                tree = ast.parse(source)
                for node in ast.walk(tree):
                    if isinstance(node, ast.Call):
                        if isinstance(node.func, ast.Name) and node.func.id in func_names:
                            # Find which function this call is inside
                            caller_file = Path(filepath).name
                            self.add_call_edge(caller_file, node.func.id)
            except SyntaxError:
                pass

    def get_impact(self, node_name: str) -> dict:
        """Return nodes affected if this node changes."""
        if node_name not in self.G:
            return {"affected": [], "risk": "Unknown"}
        predecessors = list(self.G.predecessors(node_name))
        successors = list(self.G.successors(node_name))
        risk = "High" if len(predecessors) > 3 else "Medium" if predecessors else "Low"
        return {
            "node": node_name,
            "depends_on": predecessors,
            "affects": successors,
            "risk": risk,
        }

    def to_dict(self) -> dict:
        """Serialize graph for API/UI consumption."""
        return {
            "nodes": [{"id": n, **self.G.nodes[n]} for n in self.G.nodes],
            "edges": [{"from": u, "to": v, **self.G.edges[u, v]} for u, v in self.G.edges],
        }

    def summary_stats(self) -> dict:
        return {
            "total_nodes": self.G.number_of_nodes(),
            "total_edges": self.G.number_of_edges(),
            "functions": sum(1 for _, d in self.G.nodes(data=True) if d.get("type") == "function"),
            "files": sum(1 for _, d in self.G.nodes(data=True) if d.get("type") == "file"),
            "docs": sum(1 for _, d in self.G.nodes(data=True) if d.get("type") == "doc"),
        }