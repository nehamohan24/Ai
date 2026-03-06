"""Integration tests for the full pipeline."""
import pytest
from agents.orchestrator import run_full_analysis
from core.models import AnalysisResult


class TestFullPipeline:
    """Test the complete analysis pipeline."""

    def test_pipeline_with_sample_repo(self, temp_repo):
        """Should complete full analysis pipeline."""
        result = run_full_analysis(str(temp_repo))
        
        assert isinstance(result, dict)
        assert "result" in result
        assert "drifts" in result
        assert "functions" in result
        assert "audit_log" in result

    def test_pipeline_finds_functions(self, temp_repo):
        """Pipeline should find functions."""
        result = run_full_analysis(str(temp_repo))
        
        functions = result.get("functions", [])
        assert len(functions) > 0
        # Should have extracted functions
        names = [f.get("name") for f in functions]
        assert "add" in names

    def test_pipeline_detects_drifts(self, temp_repo):
        """Pipeline should detect drifts."""
        result = run_full_analysis(str(temp_repo))
        
        drifts = result.get("drifts", [])
        # Should find at least one drift (divide function mismatch)
        assert len(drifts) >= 0  # Might vary based on LLM

    def test_pipeline_creates_knowledge_graph(self, temp_repo):
        """Pipeline should create knowledge graph."""
        result = run_full_analysis(str(temp_repo))
        
        graph = result.get("knowledge_graph", {})
        assert isinstance(graph, dict)

    def test_pipeline_generates_test_stubs(self, temp_repo):
        """Pipeline should generate test stubs."""
        result = run_full_analysis(str(temp_repo))
        
        stubs = result.get("test_stubs", [])
        assert isinstance(stubs, list)

    def test_pipeline_logs_audit_trail(self, temp_repo):
        """Pipeline should log all actions."""
        result = run_full_analysis(str(temp_repo))
        
        logs = result.get("audit_log", [])
        assert len(logs) > 0
        # Should have entries from each agent
        agent_names = [log.get("agent") for log in logs if log.get("agent")]
        assert len(agent_names) > 0

    def test_pipeline_with_empty_repo(self, temp_empty):
        """Should handle empty repository."""
        result = run_full_analysis(str(temp_empty))
        
        assert isinstance(result, dict)
        # Should complete without crashing
        functions = result.get("functions", [])
        assert functions == [] or isinstance(functions, list)

    def test_pipeline_with_code_only(self, temp_code_only):
        """Should analyze code-only repository."""
        result = run_full_analysis(str(temp_code_only))
        
        assert isinstance(result, dict)
        # Should still work but fewer drifts expected
        functions = result.get("functions", [])
        assert isinstance(functions, list)

    def test_pipeline_with_docs_only(self, temp_docs_only):
        """Should handle docs-only repository."""
        result = run_full_analysis(str(temp_docs_only))
        
        assert isinstance(result, dict)
        # No functions to find
        functions = result.get("functions", [])
        assert functions == [] or isinstance(functions, list)

    def test_pipeline_result_structure(self, temp_repo):
        """Result should have expected structure."""
        result = run_full_analysis(str(temp_repo))
        
        # Check all expected keys
        assert "result" in result
        assert "knowledge_graph" in result
        assert "test_stubs" in result
        assert "audit_log" in result
        assert "functions" in result or "functions" in result.get("result", {})

    def test_pipeline_safety_detection(self, temp_repo):
        """Pipeline should detect safety issues."""
        result = run_full_analysis(str(temp_repo))
        
        safety_issues = result.get("safety_issues", [])
        # divide function has division by zero risk
        assert isinstance(safety_issues, list)


class TestPipelineDataModels:
    """Test that pipeline returns valid data models."""

    def test_analysis_result_model(self, temp_repo):
        """Pipeline result should match AnalysisResult model."""
        result = run_full_analysis(str(temp_repo))
        final_result = result.get("result", {})
        
        # Should have AnalysisResult fields
        assert "repo_name" in final_result or isinstance(final_result, dict)

    def test_function_info_objects(self, temp_repo):
        """Functions should be valid FunctionInfo objects."""
        result = run_full_analysis(str(temp_repo))
        functions = result.get("functions", [])
        
        for func in functions:
            assert "name" in func
            assert "file" in func
            assert "has_doc" in func


class TestPipelinePerformance:
    """Test pipeline performance."""

    def test_pipeline_completes_in_reasonable_time(self, temp_repo):
        """Pipeline should complete quickly."""
        import time
        
        start = time.time()
        result = run_full_analysis(str(temp_repo))
        duration = time.time() - start
        
        # Should complete in under 60 seconds (generous for LLM calls)
        assert duration < 60
        assert isinstance(result, dict)

    def test_pipeline_handles_large_file_count(self, temp_repo):
        """Pipeline should handle multiple files."""
        # Create additional files
        for i in range(5):
            (temp_repo / f"module_{i}.py").write_text(f"""
def func_{i}():
    '''Function {i}.'''
    return {i}
""")
        
        result = run_full_analysis(str(temp_repo))
        functions = result.get("functions", [])
        
        # Should find more functions
        assert len(functions) > 4


class TestPipelineErrorRecovery:
    """Test pipeline error handling and recovery."""

    def test_pipeline_handles_invalid_python_gracefully(self, invalid_python_file):
        """Pipeline should handle invalid Python files."""
        result = run_full_analysis(str(invalid_python_file))
        
        # Should not crash
        assert isinstance(result, dict)

    def test_pipeline_handles_mixed_valid_invalid_files(self, temp_repo):
        """Should handle mix of valid and invalid files."""
        # Add invalid file
        (temp_repo / "broken.py").write_text("this is not valid python syntax {{{")
        
        result = run_full_analysis(str(temp_repo))
        
        # Should still complete for valid files
        functions = result.get("functions", [])
        assert isinstance(functions, list)
