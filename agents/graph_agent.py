from core.models import FunctionInfo
from graph.knowledge_graph import KnowledgeGraph

class GraphAgent:
    def run(self, code_files: dict, functions: list[dict]) -> KnowledgeGraph:
        from core.models import FunctionInfo as FI
        kg = KnowledgeGraph()
        fn_objects = [FI(**f) for f in functions]
        kg.build_from_source(code_files, fn_objects)
        print(f"[GraphAgent] {kg.summary_stats()}")
        return kg