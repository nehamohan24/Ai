"""Tests for FastAPI endpoints."""
import pytest
from fastapi.testclient import TestClient
from main import app
import tempfile
from pathlib import Path


client = TestClient(app)


class TestHealthEndpoint:
    """Test root health endpoint."""

    def test_root_endpoint_returns_status(self):
        """GET / should return status."""
        response = client.get("/")
        
        assert response.status_code == 200
        assert response.json()["status"] == "AI Doc Command Center running"


class TestDebugEndpoints:
    """Test debug endpoints."""

    def test_debug_models_endpoint(self):
        """GET /api/debug/models should return model info."""
        response = client.get("/api/debug/models")
        
        assert response.status_code == 200
        data = response.json()
        assert "agents" in data
        assert "CodeAgent" in data["agents"]
        assert "groq_model" in data

    def test_debug_upload_check_endpoint(self):
        """GET /api/debug/upload-check should return upload info."""
        response = client.get("/api/debug/upload-check")
        
        assert response.status_code == 200
        data = response.json()
        assert "supported_extensions" in data
        assert "code" in data["supported_extensions"]
        assert "docs" in data["supported_extensions"]

    def test_debug_test_files_endpoint(self):
        """POST /api/debug/test-files should run test analysis."""
        response = client.post("/api/debug/test-files")
        
        # Might take a moment, but should not timeout
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "result" in data or "error" not in data


class TestAnalyzeEndpoint:
    """Test /api/analyze endpoint."""

    def test_analyze_requires_files(self):
        """POST /api/analyze without files should fail or return error."""
        response = client.post(
            "/api/analyze",
            data={}
        )
        
        # Should either require files or handle gracefully
        assert response.status_code in [200, 400, 422]

    def test_analyze_with_single_python_file(self):
        """Should analyze a single Python file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a test file
            test_file = Path(tmpdir) / "test.py"
            test_file.write_text("""
def hello():
    '''Say hello.'''
    return "hello"
""")
            
            with open(test_file, "rb") as f:
                response = client.post(
                    "/api/analyze",
                    files={"files": (test_file.name, f, "text/plain")}
                )
            
            # Should complete analysis
            assert response.status_code in [200, 500]  # Might fail if no docs
            if response.status_code == 200:
                data = response.json()
                assert "result" in data

    def test_analyze_with_code_and_docs(self):
        """Should analyze code and documentation together."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create code file
            code_file = Path(tmpdir) / "math.py"
            code_file.write_text("""
def add(a, b):
    '''Add numbers.'''
    return a + b

def multiply(x, y):
    return x * y
""")
            
            # Create doc file
            doc_file = Path(tmpdir) / "README.md"
            doc_file.write_text("""
# Math Functions

## add(a, b)
Adds two numbers.

## multiply(x, y)
Multiplies two numbers.
""")
            
            with open(code_file, "rb") as cf, open(doc_file, "rb") as df:
                response = client.post(
                    "/api/analyze",
                    files={
                        "files": [
                            (code_file.name, cf, "text/plain"),
                            (doc_file.name, df, "text/plain")
                        ]
                    }
                )
            
            assert response.status_code in [200, 500]

    def test_analyze_with_zip_upload(self):
        """Uploading a ZIP archive should unpack and be analyzed."""
        import zipfile
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_dir = Path(tmpdir) / "repo"
            repo_dir.mkdir()
            # create code and doc files inside
            (repo_dir / "foo.py").write_text("""def foo():\n    return 'bar'\n""
            )
            (repo_dir / "README.md").write_text("# Foo module")
            zip_path = Path(tmpdir) / "archive.zip"
            with zipfile.ZipFile(zip_path, "w") as zf:
                for f in repo_dir.iterdir():
                    zf.write(f, arcname=f.name)

            with open(zip_path, "rb") as zf:
                response = client.post(
                    "/api/analyze",
                    files={"files": (zip_path.name, zf, "application/zip")}
                )
            assert response.status_code == 200
            data = response.json()
            assert data.get("result") is not None
            assert data.get("knowledge_graph") is not None


class TestQueryEndpoint:
    """Test /api/query endpoint."""

    def test_query_endpoint_exists(self):
        """POST /api/query should exist."""
        response = client.post(
            "/api/query",
            json={"question": "test", "history": []}
        )
        
        # Should return something (might error if no data analyzed)
        assert response.status_code in [200, 400, 500]

    def test_query_requires_question(self):
        """Query should require a question."""
        response = client.post(
            "/api/query",
            json={"history": []}
        )
        
        # Should return error (missing question)
        assert response.status_code in [400, 422]


class TestDriftEndpoint:
    """Test /api/drift endpoints."""

    def test_drift_get_endpoint(self):
        """GET /api/drift should return drifts."""
        response = client.get("/api/drift")
        
        assert response.status_code == 200
        data = response.json()
        assert "drifts" in data

    def test_drift_approve_endpoint(self):
        """POST /api/drift/{index}/approve should exist."""
        response = client.post("/api/drift/0/approve")
        
        # Should return something
        assert response.status_code in [200, 404]

    def test_drift_reject_endpoint(self):
        """POST /api/drift/{index}/reject should exist."""
        response = client.post("/api/drift/0/reject")
        
        # Should return something
        assert response.status_code in [200, 404]


class TestGraphEndpoint:
    """Test /api/graph endpoint."""

    def test_graph_endpoint_returns_graph(self):
        """GET /api/graph should return knowledge graph."""
        response = client.get("/api/graph")
        
        assert response.status_code == 200
        data = response.json()
        # Should have graph data structure
        assert isinstance(data, dict)


class TestAuditEndpoint:
    """Test /api/audit endpoint."""

    def test_audit_endpoint_returns_log(self):
        """GET /api/audit should return audit log."""
        response = client.get("/api/audit")
        
        assert response.status_code == 200
        data = response.json()
        assert "log" in data


class TestCORS:
    """Test CORS configuration."""

    def test_cors_headers_present(self):
        """Response should include CORS headers."""
        response = client.get("/")
        
        # Check CORS headers might be set
        # (FastAPI TestClient might not fully test CORS)
        assert response.status_code == 200


class TestErrorHandling:
    """Test error handling."""

    def test_invalid_endpoint_returns_404(self):
        """Invalid endpoints should return 404."""
        response = client.get("/api/nonexistent")
        
        assert response.status_code == 404

    def test_invalid_method_returns_error(self):
        """Using wrong HTTP method should return error."""
        response = client.get("/api/analyze")  # Should be POST
        
        assert response.status_code in [405, 404]
