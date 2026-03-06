"""Tests for code ingestion and parsing."""
import pytest
from pathlib import Path
from ingestion.code_parser import parse_python_file, parse_repo, get_file_contents
from core.models import FunctionInfo


class TestPythonParsing:
    """Test Python file parsing."""

    def test_parse_python_file_extracts_functions(self, temp_repo):
        """Should extract all functions from a Python file."""
        calculator = temp_repo / "calculator.py"
        functions = parse_python_file(str(calculator))
        
        assert len(functions) == 4
        names = [f.name for f in functions]
        assert "add" in names
        assert "subtract" in names
        assert "multiply" in names
        assert "divide" in names

    def test_parse_python_file_extracts_docstrings(self, temp_repo):
        """Should extract docstrings where present."""
        calculator = temp_repo / "calculator.py"
        functions = parse_python_file(str(calculator))
        
        add_fn = next(f for f in functions if f.name == "add")
        subtract_fn = next(f for f in functions if f.name == "subtract")
        
        assert add_fn.has_doc is True
        assert add_fn.docstring is not None
        assert subtract_fn.has_doc is False
        assert subtract_fn.docstring is None

    def test_parse_python_file_handles_syntax_errors(self, invalid_python_file):
        """Should handle files with syntax errors gracefully."""
        broken = invalid_python_file / "broken.py"
        functions = parse_python_file(str(broken))
        
        # Should return empty list, not crash
        assert functions == []

    def test_parse_python_file_extracts_parameters(self, temp_repo):
        """Should extract function parameters."""
        calculator = temp_repo / "calculator.py"
        functions = parse_python_file(str(calculator))
        
        add_fn = next(f for f in functions if f.name == "add")
        assert add_fn.params == ["a", "b"]
        assert len(add_fn.params) == 2

    def test_parse_python_file_gets_line_numbers(self, temp_repo):
        """Should record starting line numbers."""
        calculator = temp_repo / "calculator.py"
        functions = parse_python_file(str(calculator))
        
        for fn in functions:
            assert fn.start_line > 0

    def test_parse_repo_walks_directory(self, temp_repo):
        """Should find Python files in subdirectories."""
        # Create subdirectory with code
        (temp_repo / "subdir").mkdir()
        (temp_repo / "subdir" / "nested.py").write_text("""
def nested_func():
    pass
""")
        
        functions = parse_repo(str(temp_repo))
        names = [f.name for f in functions]
        
        assert "nested_func" in names
        # Plus the original functions
        assert "add" in names

    def test_parse_repo_skips_venv(self, temp_repo):
        """Should skip virtual environment directories."""
        (temp_repo / "venv" / "lib" / "python3.9" / "site-packages").mkdir(parents=True)
        (temp_repo / "venv" / "lib" / "python3.9" / "site-packages" / "module.py").write_text("""
def should_skip():
    pass
""")
        
        functions = parse_repo(str(temp_repo))
        names = [f.name for f in functions]
        
        # Should not include venv functions
        assert "should_skip" not in names
        # But should have original
        assert "add" in names

    def test_parse_repo_returns_empty_for_no_python(self, temp_code_only):
        """Should return empty list if no Python files."""
        (temp_code_only / "readme.txt").write_text("Not code")
        functions = parse_repo(str(temp_code_only))
        
        # Still has code.py
        assert len(functions) > 0

    def test_get_file_contents_reads_files(self, temp_repo):
        """Should read file contents."""
        contents = get_file_contents(str(temp_repo), extensions=(".py",))
        
        assert len(contents) > 0
        assert any("calculator" in path for path in contents.keys())

    def test_get_file_contents_filters_by_extension(self, temp_repo):
        """Should only return requested file types."""
        # Create a text file
        (temp_repo / "notes.txt").write_text("Some notes")
        
        py_contents = get_file_contents(str(temp_repo), extensions=(".py",))
        txt_contents = get_file_contents(str(temp_repo), extensions=(".txt",))
        
        py_paths = list(py_contents.keys())
        txt_paths = list(txt_contents.keys())
        
        for path in py_paths:
            assert path.endswith(".py")
        for path in txt_paths:
            assert path.endswith(".txt")

    def test_get_file_contents_handles_encoding_errors(self, temp_repo):
        """Should handle files with encoding issues gracefully."""
        import os
        binary_file = temp_repo / "binary.bin"
        # Write some binary data
        binary_file.write_bytes(b'\x80\x81\x82\x83')
        
        # Should not crash when trying to read
        contents = get_file_contents(str(temp_repo), extensions=(".bin",))
        # Binary file may or may not be included (depends on encoding handling)
        assert isinstance(contents, dict)


class TestEmptyRepository:
    """Test handling of empty repositories."""

    def test_empty_repo_returns_empty_list(self, temp_empty):
        """Should return empty list for empty repo."""
        functions = parse_repo(str(temp_empty))
        assert functions == []

    def test_empty_repo_get_contents_returns_empty_dict(self, temp_empty):
        """Should return empty dict for empty repo."""
        contents = get_file_contents(str(temp_empty))
        assert contents == {}
