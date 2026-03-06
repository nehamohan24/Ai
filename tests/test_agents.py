"""Tests for individual agents."""
import pytest
from agents.code_agent import CodeAgent
from agents.doc_agent import DocAgent
from agents.graph_agent import GraphAgent
from core.models import FunctionInfo


class TestCodeAgent:
    """Test CodeAgent functionality."""

    def test_code_agent_finds_functions(self, temp_repo):
        """Should find all functions in repo."""
        agent = CodeAgent()
        functions, files = agent.run(str(temp_repo))
        
        assert len(functions) > 0
        assert len(files) > 0
        names = [f.name for f in functions]
        assert "add" in names

    def test_code_agent_returns_file_contents(self, temp_repo):
        """Should return code file contents."""
        agent = CodeAgent()
        functions, files = agent.run(str(temp_repo))
        
        assert isinstance(files, dict)
        assert len(files) > 0

    def test_code_agent_with_empty_repo(self, temp_empty):
        """Should handle empty repository."""
        agent = CodeAgent()
        functions, files = agent.run(str(temp_empty))
        
        assert functions == []
        assert files == {}

    def test_code_agent_marks_documented_functions(self, temp_repo):
        """Should mark functions with docstrings."""
        agent = CodeAgent()
        functions, _ = agent.run(str(temp_repo))
        
        add_fn = next((f for f in functions if f.name == "add"), None)
        subtract_fn = next((f for f in functions if f.name == "subtract"), None)
        
        assert add_fn is not None
        assert add_fn.has_doc is True
        assert subtract_fn is not None
        assert subtract_fn.has_doc is False


class TestDocAgent:
    """Test DocAgent functionality."""

    def test_doc_agent_finds_markdown_files(self, temp_repo):
        """Should find Markdown files."""
        agent = DocAgent()
        docs = agent.run(str(temp_repo))
        
        assert len(docs) > 0
        assert any(".md" in path for path in docs.keys())

    def test_doc_agent_reads_file_contents(self, temp_repo):
        """Should read documentation file contents."""
        agent = DocAgent()
        docs = agent.run(str(temp_repo))
        
        assert isinstance(docs, dict)
        for content in docs.values():
            assert isinstance(content, str)
            assert len(content) > 0

    def test_doc_agent_with_no_docs(self, temp_code_only):
        """Should return empty dict if no documentation."""
        agent = DocAgent()
        docs = agent.run(str(temp_code_only))
        
        assert docs == {}

    def test_doc_agent_with_multiple_formats(self, temp_repo):
        """Should support multiple documentation formats."""
        # Add .rst file
        (temp_repo / "index.rst").write_text("Documentation\n==============\n\nSome content")
        
        agent = DocAgent()
        docs = agent.run(str(temp_repo))
        
        # Should find both .md and .rst
        assert len(docs) >= 2
        formats = [path.split(".")[-1] for path in docs.keys()]
        assert "md" in formats
        assert "rst" in formats


class TestGraphAgent:
    """Test GraphAgent functionality."""

    def test_graph_agent_creates_graph(self, temp_repo, sample_functions):
        """Should create knowledge graph from functions."""
        agent = GraphAgent()
        code_files = {
            "calc.py": "def add(a,b):\n    return a+b"
        }
        
        # GraphAgent.run returns a KnowledgeGraph object
        kg = agent.run(code_files, sample_functions)
        
        assert kg is not None
        assert hasattr(kg, "to_dict")

    def test_graph_agent_with_empty_functions(self, temp_repo):
        """Should handle empty function list."""
        agent = GraphAgent()
        code_files = {"empty.py": "# No functions"}
        
        kg = agent.run(code_files, [])
        
        # Should still return a graph object
        assert kg is not None

    def test_graph_agent_summary_stats(self, temp_repo, sample_functions):
        """Should provide summary statistics."""
        agent = GraphAgent()
        code_files = {"test.py": "# test"}
        
        kg = agent.run(code_files, sample_functions)
        stats = kg.summary_stats()
        
        assert isinstance(stats, str)
        assert len(stats) > 0


class TestAgentIntegration:
    """Integration tests between agents."""

    def test_code_agent_output_valid_for_next_agent(self, temp_repo):
        """CodeAgent output should work with other agents."""
        code_agent = CodeAgent()
        functions, code_files = code_agent.run(str(temp_repo))
        
        # Functions should be FunctionInfo objects
        assert all(isinstance(f, FunctionInfo) for f in functions)
        
        # GraphAgent should accept this
        graph_agent = GraphAgent()
        kg = graph_agent.run(code_files, functions)
        assert kg is not None

    def test_doc_agent_output_readable(self, temp_repo):
        """DocAgent output should be readable strings."""
        doc_agent = DocAgent()
        docs = doc_agent.run(str(temp_repo))
        
        for path, content in docs.items():
            assert isinstance(path, str)
            assert isinstance(content, str)
            assert len(content) > 0


class TestAgentErrorHandling:
    """Test error handling in agents."""

    def test_code_agent_handles_invalid_path(self):
        """Should handle invalid repository path."""
        agent = CodeAgent()
        # This should not crash - might return empty results
        functions, files = agent.run("/nonexistent/path/to/repo")
        
        # Should return empty lists
        assert isinstance(functions, list)
        assert isinstance(files, dict)

    def test_doc_agent_handles_invalid_path(self):
        """Should handle invalid repository path."""
        agent = DocAgent()
        # This should not crash
        docs = agent.run("/nonexistent/path")
        
        assert isinstance(docs, dict)
        assert len(docs) == 0
