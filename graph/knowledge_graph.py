"""
NetworkX-based knowledge graph.
Nodes: functions, classes, files, doc sections, tests, libraries, variables, commits.
Edges: calls, imports, documentation references, depends_on, tested_by, modified_in, belongs_to, affects.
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
                        has_doc=fn.has_doc, drifted=fn.drifted, params=fn.params)

    def add_class(self, name: str, file: str):
        self.G.add_node(name, type="class", file=file)

    def add_variable(self, name: str, file: str):
        self.G.add_node(name, type="variable", file=file)

    def add_library(self, name: str):
        self.G.add_node(name, type="library", name=name)

    def add_test(self, name: str, file: str):
        self.G.add_node(name, type="test", file=file)

    def add_commit(self, commit_id: str, message: str, author: str):
        self.G.add_node(commit_id, type="commit", message=message, author=author)

    def add_file_node(self, filepath: str):
        name = Path(filepath).name
        self.G.add_node(name, type="file", path=filepath)

    def add_doc_node(self, doc_path: str):
        name = Path(doc_path).name
        self.G.add_node(name, type="doc", path=doc_path)

    def add_call_edge(self, caller: str, callee: str):
        self.G.add_edge(caller, callee, relation="calls")

    def add_import_edge(self, importer: str, imported: str):
        self.G.add_edge(importer, imported, relation="imports")

    def add_depends_on_edge(self, dependent: str, dependency: str):
        self.G.add_edge(dependent, dependency, relation="depends_on")

    def add_doc_ref_edge(self, func_name: str, doc_name: str):
        self.G.add_edge(func_name, doc_name, relation="documented_in")

    def add_tested_by_edge(self, code_name: str, test_name: str):
        self.G.add_edge(code_name, test_name, relation="tested_by")

    def add_modified_in_edge(self, code_name: str, commit_id: str):
        self.G.add_edge(code_name, commit_id, relation="modified_in")

    def add_belongs_to_edge(self, child: str, parent: str):
        self.G.add_edge(child, parent, relation="belongs_to")

    def add_affects_edge(self, changer: str, affected: str):
        self.G.add_edge(changer, affected, relation="affects")

    def build_from_source(self, source_files: dict[str, str], functions: list[FunctionInfo], doc_files: dict[str, str] = None):
        """Build graph from parsed functions, classes, imports, and their relationships."""
        func_names = {f.name for f in functions}
        class_names = set()
        var_names = set()
        lib_names = set()

        for fn in functions:
            self.add_function(fn)
            file_node = Path(fn.file).name
            self.add_file_node(fn.file)
            self.G.add_edge(file_node, fn.name, relation="contains")

        # Detect calls, classes, imports, variables via AST
        for filepath, source in source_files.items():
            try:
                tree = ast.parse(source)
                file_node = Path(filepath).name

                # First pass: collect all class names and imports
                for node in tree.body:
                    if isinstance(node, ast.ClassDef):
                        class_names.add(node.name)
                        self.add_class(node.name, filepath)
                        self.add_belongs_to_edge(node.name, file_node)
                        
                    elif isinstance(node, ast.Import):
                        for alias in node.names:
                            lib_name = alias.name.split('.')[0]
                            lib_names.add(lib_name)
                            self.add_library(lib_name)
                            self.add_import_edge(file_node, lib_name)
                            
                    elif isinstance(node, ast.ImportFrom):
                        if node.module:
                            lib_name = node.module.split('.')[0]
                            lib_names.add(lib_name)
                            self.add_library(lib_name)
                            self.add_import_edge(file_node, lib_name)
                            
                    elif isinstance(node, ast.Assign):
                        for target in node.targets:
                            if isinstance(target, ast.Name):
                                var_names.add(target.id)
                                self.add_variable(target.id, filepath)
                                self.add_belongs_to_edge(target.id, file_node)

                # Second pass: detect function calls and relationships
                for node in ast.walk(tree):
                    if isinstance(node, ast.Call):
                        if isinstance(node.func, ast.Name) and node.func.id in func_names:
                            self.add_call_edge(file_node, node.func.id)
                        elif isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
                            # Method call - link class to function if possible
                            if node.func.value.id in class_names:
                                self.add_call_edge(node.func.value.id, node.func.attr)

            except (SyntaxError, AttributeError) as e:
                print(f"[KnowledgeGraph] Parse error in {filepath}: {e}")

        # Link functions to classes if they are methods
        for fn in functions:
            for cls in class_names:
                if fn.file and cls in str(fn.file):  # Heuristic: if class name in file
                    self.add_belongs_to_edge(fn.name, cls)

        print(f"[KnowledgeGraph] Detected: {len(class_names)} classes, {len(var_names)} variables, {len(lib_names)} libraries")

        # Basic doc drift detection and link docs
        if doc_files:
            for doc_path, content in doc_files.items():
                self.add_doc_node(doc_path)
                doc_node = Path(doc_path).name
                for fn in functions:
                    # Check if function is mentioned in docs
                    if fn.name.lower() in content.lower():
                        self.add_doc_ref_edge(fn.name, doc_node)
                        if not fn.has_doc:
                            fn.drifted = True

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

    def detect_drift(self) -> list[dict]:
        """Detect documentation drift: functions without docs or mismatched."""
        drifted = []
        for node, data in self.G.nodes(data=True):
            if data.get("type") == "function":
                if not data.get("has_doc") or data.get("drifted"):
                    drifted.append({
                        "function": node,
                        "file": data.get("file"),
                        "issue": "No documentation" if not data.get("has_doc") else "Drifted"
                    })
        return drifted

    def intelligent_search(self, query: str) -> list[dict]:
        """Search for nodes related to query."""
        results = []
        query_lower = query.lower()
        for node, data in self.G.nodes(data=True):
            if query_lower in node.lower() or query_lower in str(data).lower():
                results.append({"node": node, "type": data.get("type"), "data": data})
        return results

    def dependency_tracking(self, node_name: str) -> dict:
        """Track all dependencies of a node."""
        if node_name not in self.G:
            return {}
        deps = nx.descendants(self.G, node_name)
        return {"node": node_name, "dependencies": list(deps)}

    def assist_ai(self, action: str, node_name: str) -> dict:
        """Provide AI assistance based on graph knowledge."""
        if action == "suggest_updates":
            impact = self.get_impact(node_name)
            return {"suggestions": [f"Update {aff}" for aff in impact["affects"]]}
        elif action == "check_safety":
            impact = self.get_impact(node_name)
            return {"safe": impact["risk"] == "Low", "risk": impact["risk"]}
        return {}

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
            "classes": sum(1 for _, d in self.G.nodes(data=True) if d.get("type") == "class"),
            "variables": sum(1 for _, d in self.G.nodes(data=True) if d.get("type") == "variable"),
            "libraries": sum(1 for _, d in self.G.nodes(data=True) if d.get("type") == "library"),
            "tests": sum(1 for _, d in self.G.nodes(data=True) if d.get("type") == "test"),
            "commits": sum(1 for _, d in self.G.nodes(data=True) if d.get("type") == "commit"),
            "files": sum(1 for _, d in self.G.nodes(data=True) if d.get("type") == "file"),
            "docs": sum(1 for _, d in self.G.nodes(data=True) if d.get("type") == "doc"),
        }