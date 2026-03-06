"""
AST-based code parser using tree-sitter.
Extracts functions, classes, imports and docstrings.
"""
import ast
import os
from pathlib import Path
from core.models import FunctionInfo


def parse_python_file(filepath: str) -> list[FunctionInfo]:
    """Parse a Python file and extract all function/method definitions."""
    functions = []
    try:
        source = Path(filepath).read_text(encoding="utf-8", errors="ignore")
        tree = ast.parse(source)
    except SyntaxError:
        return functions

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            params = [arg.arg for arg in node.args.args if arg.arg != "self"]
            docstring = ast.get_docstring(node)
            functions.append(FunctionInfo(
                name=node.name,
                file=filepath,
                params=params,
                docstring=docstring,
                has_doc=bool(docstring),
                start_line=node.lineno,
            ))
    return functions


def parse_repo(repo_path: str) -> list[FunctionInfo]:
    """Walk an entire repo directory and parse all Python files."""
    all_functions = []
    for root, _, files in os.walk(repo_path):
        # Skip hidden dirs, venv, __pycache__
        if any(skip in root for skip in [".git", "__pycache__", "venv", ".venv", "node_modules"]):
            continue
        for fname in files:
            if fname.endswith(".py"):
                fpath = os.path.join(root, fname)
                all_functions.extend(parse_python_file(fpath))
    return all_functions


def get_file_contents(repo_path: str, extensions: tuple = (".py",)) -> dict[str, str]:
    """Return {filepath: content} for all matching files."""
    contents = {}
    for root, _, files in os.walk(repo_path):
        if any(skip in root for skip in [".git", "__pycache__", "venv", ".venv"]):
            continue
        for fname in files:
            if fname.endswith(extensions):
                fpath = os.path.join(root, fname)
                try:
                    contents[fpath] = Path(fpath).read_text(encoding="utf-8", errors="ignore")
                except Exception:
                    pass
    return contents