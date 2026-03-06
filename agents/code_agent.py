from ingestion.code_parser import parse_repo, get_file_contents
from core.models import FunctionInfo

class CodeAgent:
    def run(self, repo_path: str) -> tuple[list[FunctionInfo], dict]:
        functions = parse_repo(repo_path)
        code_files = get_file_contents(repo_path, extensions=(".py", ".js", ".ts"))
        print(f"[CodeAgent] Found {len(functions)} functions in {len(code_files)} files")
        return functions, code_files