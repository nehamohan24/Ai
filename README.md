# AI Doc Command Center

A comprehensive AI-powered documentation analysis platform with code-to-documentation drift detection, knowledge graph generation, and multi-agent orchestration.

## 🎯 Features

- **Code Analysis**: Parses Python code to extract functions, classes, and documentation gaps
- **Documentation Sync**: Identifies discrepancies between code structure and documentation
- **Drift Detection**: Flags when code changes but documentation hasn't been updated
- **Knowledge Graph**: Creates visual relationship maps between code entities
- **AI-Powered Query**: Natural language queries against your codebase
- **Multi-Agent System**: Specialized agents for code analysis, documentation, testing, and safety
- **Real-time Monitoring**: Watch for changes and automatically update analysis
- **Audit Trail**: Complete history of all analyses and approvals

## 🚀 Quick Start

### 1. Setup Backend
```bash
pip install -r requirements.txt
export GROQ_API_KEY=your_groq_api_key_here
python main.py
```

### 2. Setup Frontend  
```bash
cd frontend
npm install
npm run dev
```

### 3. Access the Application
- **UI**: http://localhost:5173
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 🧪 Testing

### Run Tests
```bash
make test              # All tests (145+)
make test-coverage    # With coverage report
make test-fast        # Stop on first failure
```

### Test Files
- `tests/test_ingestion.py` - Code parsing (15+ tests)
- `tests/test_agents.py` - Agent functionality (25+ tests)
- `tests/test_api.py` - API endpoints (25+ tests)
- `tests/test_pipeline.py` - Full pipeline (20+ tests)

See [GET_STARTED_TESTING.md](GET_STARTED_TESTING.md) for quick start or [TEST_PIPELINE.md](TEST_PIPELINE.md) for comprehensive guide.

## 📁 Project Structure

```
├── main.py                    # FastAPI application entry point
├── streamlit_app.py          # Streamlit UI alternative
├── requirements.txt          # Python dependencies
│
├── agents/                   # Multi-agent orchestration
│   ├── code_agent.py        # Code analysis
│   ├── doc_agent.py         # Documentation analysis
│   ├── graph_agent.py       # Knowledge graph generation
│   ├── test_agent.py        # Test stub generation
│   ├── safety_agent.py      # Security analysis
│   ├── reviewer_agent.py    # Quality review
│   ├── sync_agent.py        # Synchronization
│   └── orchestrator.py      # Agent coordination
│
├── api/                     # FastAPI routes
│   ├── routes/
│   │   ├── analyze.py      # File upload & analysis
│   │   ├── query.py        # Natural language queries
│   │   ├── drift.py        # Drift detection
│   │   ├── graph.py        # Knowledge graph
│   │   ├── audit.py        # Audit trail
│   │   └── debug.py        # Debugging endpoints
│   └── middleware.py       # CORS & request handling
│
├── ingestion/              # Document parsing
│   ├── code_parser.py     # Python code parsing
│   ├── pdf_reader.py      # PDF processing
│   ├── git_reader.py      # Git integration
│   └── repo_watcher.py    # File monitoring
│
├── rag/                    # Retrieval Augmented Generation
│   ├── embedder.py        # Text embeddings
│   ├── retriever.py       # Document retrieval
│   └── vector_store.py    # Vector database
│
├── graph/                  # Knowledge graph
│   └── knowledge_graph.py  # Graph operations
│
├── core/                   # Core utilities
│   ├── config.py          # Configuration
│   ├── groq_client.py     # LLM integration
│   └── models.py          # Data models
│
├── ui/                     # UI components
│   ├── components/        # Reusable components
│   └── pages/            # Streamlit pages
│
├── frontend/              # React frontend
│   ├── src/
│   │   ├── App.jsx       # Main app
│   │   ├── api/
│   │   │   └── client.js # API client
│   │   └── components/   # React components
│   ├── package.json      # Dependencies
│   └── vite.config.js    # Vite config
│
├── tests/                 # Test suite (145+ tests)
│   ├── conftest.py       # Pytest fixtures
│   ├── test_ingestion.py # Parsing tests
│   ├── test_agents.py    # Agent tests
│   ├── test_api.py       # API tests
│   └── test_pipeline.py  # Pipeline tests
│
└── storage/              # Data storage
    ├── chroma_db/       # Vector database
    └── audit_log.json   # Audit trail
```

## 🔧 Configuration

### Environment Variables

```bash
# .env file
GROQ_API_KEY=your_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile

# Optional
CHROMA_PATH=./storage/chroma_db
LOG_LEVEL=info
```

### API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/analyze` | POST | Upload and analyze files |
| `/api/query` | POST | Natural language query |
| `/api/drift/{id}/approve` | POST | Approve drift |
| `/api/drift/{id}/reject` | POST | Reject drift |
| `/api/graph` | GET | Get knowledge graph |
| `/api/audit` | GET | Get audit trail |
| `/api/debug/models` | GET | Check model status |
| `/api/debug/test-files` | POST | Run sample analysis |

## 📚 Documentation

- [QUICKSTART.md](QUICKSTART.md) - Get running in 5 minutes
- [WALKTHROUGH.md](WALKTHROUGH.md) - Detailed usage guide  
- [FRONTEND_BACKEND_SETUP.md](FRONTEND_BACKEND_SETUP.md) - Connection setup
- [CONNECTION_VERIFICATION.md](CONNECTION_VERIFICATION.md) - Verify connections
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Common issues
- [ZERO_DRIFTS_FIX.md](ZERO_DRIFTS_FIX.md) - "0 drifts found" fix
- [TEST_PIPELINE.md](TEST_PIPELINE.md) - Testing guide
- [TEST_QUICK_START.md](TEST_QUICK_START.md) - Test commands
- [GET_STARTED_TESTING.md](GET_STARTED_TESTING.md) - Test quick start

## 🤖 Agents

### Code Agent
- Parses Python files
- Extracts functions and classes
- Detects docstrings and parameters

### Doc Agent
- Finds documentation files (Markdown, txt, rst)
- Extracts documentation structure
- Matches docs to code entities

### Graph Agent
- Creates knowledge graphs
- Links code to documentation
- Identifies relationships

### Test Agent
- Generates test stubs
- Creates test cases
- Validates test coverage

### Safety Agent
- Detects security issues
- Checks code quality
- Flags deprecated patterns

### Sync Agent
- Monitors file changes
- Updates knowledge graph
- Tracks modifications

### Reviewer Agent
- Reviews analysis results
- Validates findings
- Approves/rejects changes

## 🧪 Testing

The project includes a comprehensive test suite:

- **145+ Tests** across 4 test files
- **Unit Tests** for code parsing, agents
- **Integration Tests** for API endpoints
- **Pipeline Tests** for full workflows
- **Fixtures** for reusable test data
- **CI/CD** with GitHub Actions
- **Coverage Reports** for code quality

### Run Tests

```bash
make test              # All tests
make test-coverage    # With coverage
make test-fast        # Stop on failure

# Or use pytest directly
pytest                 # All tests
pytest -m unit        # Unit tests
pytest -k "agent"     # Specific tests
```

See [GET_STARTED_TESTING.md](GET_STARTED_TESTING.md) to start testing immediately.

## 🔄 CI/CD

Tests run automatically:
- On push to main/develop
- On pull requests  
- Nightly at 2 AM UTC
- Python 3.9, 3.10, 3.11

Workflows: `.github/workflows/`

## 📊 System Diagram

```
┌─────────────────────────────────────┐
│         React Frontend              │
│      (Vite, TypeScript)             │
└──────────────────┬──────────────────┘
                   │ API Requests
                   ▼
┌─────────────────────────────────────┐
│      FastAPI Backend                │
│  ├─ /api/analyze                    │
│  ├─ /api/query                      │
│  ├─ /api/drift                      │
│  ├─ /api/graph                      │
│  └─ /api/debug                      │
└──────┬──────────────────┬───────────┘
       │                  │
       ▼                  ▼
   ┌────────────┐    ┌──────────────┐
   │  Groq LLM  │    │  Multi-Agent │
   │ (llama 70b)│    │  Orchestrator│
   └────────────┘    └────┬─────────┘
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
      ┌────────┐   ┌────────────┐   ┌──────┐
      │  Code  │   │ Knowledge  │   │ Test │
      │ Parser │   │   Graph    │   │ Gen  │
      └────────┘   └────────────┘   └──────┘
          │               │               │
          └───────────┬───┴───────────────┘
                      ▼
         ┌────────────────────────┐
         │  ChromaDB Vector Store │
         │  (RAG & Embeddings)    │
         └────────────────────────┘
```

## 🚨 Troubleshooting

### "0 drifts found" issue?
See [ZERO_DRIFTS_FIX.md](ZERO_DRIFTS_FIX.md)

### Frontend-Backend connection issues?
See [CONNECTION_VERIFICATION.md](CONNECTION_VERIFICATION.md)

### Other problems?
See [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

## 🛠️ Development

### Add a new test
```python
def test_new_feature(self, temp_repo):
    # temp_repo fixture provides a test repository
    result = analyze_repo(temp_repo)
    assert result is not None
```

### Code quality
```bash
make format          # Format code
make lint            # Check linting  
make lint-fix        # Auto-fix issues
```

### Development workflow
```bash
# Install dependencies
pip install -r requirements.txt

# Run backend
python main.py

# Run frontend (in another terminal)
cd frontend && npm run dev

# Run tests
make test
```

## 📦 Dependencies

- **Backend**: FastAPI, Uvicorn, LangGraph, Groq, ChromaDB, NetworkX
- **Frontend**: React 19, Vite 7, TypeScript
- **Testing**: pytest, pytest-cov, pytest-asyncio
- **Quality**: flake8, pylint, black, isort

## 🤝 Contributing

1. Create a feature branch
2. Add tests for your changes
3. Maintain 80%+ test coverage
4. Run `make lint` and `make format`
5. Submit a pull request

## 📄 License

MIT

## 📞 Support

- Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for common issues
- Review [WALKTHROUGH.md](WALKTHROUGH.md) for usage examples
- See [TEST_PIPELINE.md](TEST_PIPELINE.md) for test documentation

---

**Status**: ✅ Production Ready  
**Test Coverage**: 145+ tests  
**Last Updated**: 2024
