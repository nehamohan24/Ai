import os
from ingestion.code_parser import parse_repo, get_file_contents
from core.models import FunctionInfo

class CodeAgent:
    def run(self, repo_path: str) -> tuple[list[FunctionInfo], dict]:
        print(f"[CodeAgent] Scanning repo: {repo_path}")
        print(f"[CodeAgent] Repo exists: {os.path.exists(repo_path)}")
        
        # Debug: list all files in repo
        all_files = []
        for root, dirs, files in os.walk(repo_path):
            for f in files:
                full_path = os.path.join(root, f)
                all_files.append(f"{root}/{f}")
                print(f"[CodeAgent]   Found file: {f}")
        
        print(f"[CodeAgent] Total files in repo: {len(all_files)}")
        
        parsed = parse_repo(repo_path)
        functions = parsed["functions"]
        # For now, just return functions and code_files, but we can extend later
        code_files = get_file_contents(repo_path, extensions=(".py", ".js", ".ts"))
        print(f"[CodeAgent] Found {len(functions)} functions, {len(parsed['classes'])} classes, {len(parsed['imports'])} imports in {len(code_files)} code files")
        return functions, code_files