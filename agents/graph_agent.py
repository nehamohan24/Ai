from core.models import FunctionInfo
from graph.knowledge_graph import KnowledgeGraph

class GraphAgent:
    def run(self, code_files: dict, functions: list[dict], doc_files: dict = None) -> KnowledgeGraph:
        from core.models import FunctionInfo as FI
        kg = KnowledgeGraph()
        fn_objects = [FI(**f) for f in functions]
        
        # Convert doc_files to the expected format if needed
        doc_files = doc_files or {}
        
        print(f"[GraphAgent] Building graph with:")
        print(f"  - {len(code_files)} code files")
        print(f"  - {len(fn_objects)} functions")
        print(f"  - {len(doc_files)} doc files")
        
        kg.build_from_source(code_files, fn_objects, doc_files)
        
        stats = kg.summary_stats()
        print(f"[GraphAgent] Graph built: {stats}")
        return kg