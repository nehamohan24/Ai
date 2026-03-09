"""
AST-based code parser using tree-sitter.
Extracts functions, classes, imports and docstrings.
"""
import ast
import os
from pathlib import Path
from core.models import FunctionInfo


def parse_python_file(filepath: str) -> dict:
    """Parse a Python file and extract all function/method definitions, classes, imports."""
    functions = []
    classes = []
    imports = []
    try:
        source = Path(filepath).read_text(encoding="utf-8", errors="ignore")
        tree = ast.parse(source)
    except SyntaxError:
        return {"functions": functions, "classes": classes, "imports": imports}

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
        elif isinstance(node, ast.ClassDef):
            classes.append({"name": node.name, "file": filepath})
        elif isinstance(node, ast.Import):
            for alias in node.names:
                imports.append({"module": alias.name, "as": alias.asname})
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                for alias in node.names:
                    imports.append({"module": f"{node.module}.{alias.name}", "as": alias.asname})

    return {"functions": functions, "classes": classes, "imports": imports}


def parse_repo(repo_path: str) -> dict:
    """Walk an entire repo directory and parse all Python files."""
    all_functions = []
    all_classes = []
    all_imports = []
    py_files_found = []
    all_files = []
    
    for root, dirs, files in os.walk(repo_path):
        # Skip hidden dirs, venv, __pycache__
        if any(skip in root for skip in [".git", "__pycache__", "venv", ".venv", "node_modules"]):
            continue
        for fname in files:
            full_path = os.path.join(root, fname)
            all_files.append(fname)
            if fname.endswith(".py"):
                py_files_found.append(full_path)
                parsed = parse_python_file(full_path)
                all_functions.extend(parsed["functions"])
                all_classes.extend(parsed["classes"])
                all_imports.extend(parsed["imports"])
    
    print(f"[CodeParser] Total files in repo: {len(all_files)}")
    if all_files:
        print(f"[CodeParser] File types: {sorted(set(f.split('.')[-1] if '.' in f else 'no-ext' for f in all_files))}")
    print(f"[CodeParser] Found {len(py_files_found)} Python files, {len(all_functions)} functions, {len(all_classes)} classes, {len(all_imports)} imports")
    for f in py_files_found[:5]:  # Show first 5
        print(f"[CodeParser]   - {f}")
    
    return {
        "functions": all_functions,
        "classes": all_classes,
        "imports": all_imports,
        "py_files": py_files_found,
        "all_files": all_files
    }


def get_file_contents(repo_path: str, extensions: tuple = (".py", ".js", ".ts", ".java", ".go", ".rb", ".php", ".cpp", ".c", ".h")) -> dict[str, str]:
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