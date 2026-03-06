# Frontend-Backend Integration Guide

## Architecture Overview

The project uses a modern client-server architecture:

- **Frontend**: React + Vite (port 3000 during development)
- **Backend**: FastAPI (port 8000)
- **Communication**: RESTful API with JSON payloads
- **CORS**: Enabled for all origins in development (`*`)

## Setup Instructions

### Prerequisites

- Python 3.9+ (for backend)
- Node.js 18+ (for frontend)
- Git

### Backend Setup

1. **Create Python Virtual Environment**
   ```bash
   cd c:\Users\mohan\ai-doc-command-center
   python -m venv venv
   ```

2. **Activate Virtual Environment**
   ```powershell
   # Windows PowerShell
   .\venv\Scripts\Activate.ps1
   
   # Or Windows CMD
   .\venv\Scripts\activate.bat
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start FastAPI Backend (Terminal 1)**
   ```bash
   python main.py
   ```
   
   Expected output:
   ```
   INFO:     Uvicorn running on http://0.0.0.0:8000
   INFO:     Application startup complete
   ```

### Frontend Setup

1. **Install Node Dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Create Environment File** (if not exists)
   ```bash
   # Copy example to development
   copy .env.example .env.development
   ```

3. **Start Development Server (Terminal 2)**
   ```bash
   npm run dev
   ```
   
   Expected output:
   ```
   ➜  Local:   http://localhost:5173/
   ```

4. **Open Browser**
   Navigate to `http://localhost:5173/`

## API Configuration

### Environment Variables

The frontend uses environment variables for API configuration based on the environment:

**Development** (`.env.development`):
```
VITE_API_URL=http://localhost:8000/api
```
Backend runs locally on port 8000.

**Production** (`.env.production`):
```
VITE_API_URL=/api
```
Frontend and backend run on same domain; requests are proxied.

### Development Proxy

When running `npm run dev`, Vite automatically proxies API requests to the backend:

```
Frontend Request: http://localhost:5173/api/analyze
  ↓ (Vite Proxy)
Backend: http://localhost:8000/api/analyze
```

This proxy configuration is in `vite.config.js`:

```javascript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
    },
  },
}
```

## API Endpoints

### Analysis
- **POST** `/api/analyze` - Analyze code and documentation files
  - **Input**: FormData with `files` and optional `repo_path`
  - **Output**: Analysis results, knowledge graph, test stubs, audit logs

### Queries
- **POST** `/api/query` - Natural language query against RAG
  - **Input**: `{ question: string, history: array }`
  - **Output**: `{ answer: string, sources: array }`

### Knowledge Graph
- **GET** `/api/graph` - Retrieve knowledge graph
  - **Output**: `{ nodes: array, edges: array }`

### Drift Detection
- **GET** `/api/drift` - Get all detected drifts
  - **Output**: `{ drifts: array }`
- **POST** `/api/drift/{index}/approve` - Approve a drift fix
- **POST** `/api/drift/{index}/reject` - Reject a drift fix

### Audit
- **GET** `/api/audit` - Get audit trail
  - **Output**: `{ log: array }`

## API Client Usage

The frontend uses a centralized API client (`src/api/client.js`) that handles:
- Request configuration and headers
- Error handling and logging
- Environment-aware URL configuration
- FormData handling for file uploads

### Example Usage

```javascript
import { apiFetch, uploadFiles, queryRAG } from './api/client';

// Upload files for analysis
const result = await uploadFiles([file1, file2]);

// Query via RAG
const response = await queryRAG('What functions are undocumented?', []);

// Custom API fetch
const data = await apiFetch('/drift', { method: 'GET' });
```

## Troubleshooting

### "Connection refused" or "Cannot reach backend"

1. **Check backend is running**
   ```bash
   # Terminal should show: Uvicorn running on http://0.0.0.0:8000
   ```

2. **Check port 8000 is not blocked**
   ```powershell
   # Windows
   netstat -ano | findstr :8000
   ```

3. **Verify frontend is using correct API URL**
   - Open DevTools (F12) → Network tab
   - Look for API requests
   - Should show: `http://localhost:8000/api/...` in dev, or `/api/...` in production

### CORS Errors

Should not occur in development as backend has `allow_origins=["*"]`.

For production deployment, update CORS settings in `main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific domains
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### API Returns 422 Unprocessable Entity

- Check request format matches expected schema
- Verify FormData has correct field names (`files` for uploads)
- Check request headers (Content-Type should be auto-set by browser for FormData)

### Frontend Can't Find Files After Upload

- Files are sent via FormData in POST body
- Backend stores temporarily in `tempfile` directory
- Files are indexed into ChromaDB vector store
- Original files are cleaned up after processing

## Development Workflow

1. **Make backend changes** → FastAPI auto-reloads (via `reload=True`)
2. **Make frontend changes** → Vite hot reloads instantly
3. **Test API integration** → DevTools Network tab shows all requests/responses
4. **Debug backend** → Check terminal where `python main.py` runs for errors

## Production Deployment

When deploying to production:

1. **Build frontend**
   ```bash
   cd frontend
   npm run build
   ```
   Outputs to `frontend/dist/`

2. **Serve with backend**
   - Serve static files from `dist/` using FastAPI or reverse proxy (Nginx)
   - Use `.env.production` settings (API at `/api`)
   - Update CORS settings if needed

3. **Environment variables**
   - Set `VITE_API_URL=/api` in build environment
   - Backend should be at same domain/reverse proxy

## File Structure

```
frontend/
├── .env.example          # Example environment variables
├── .env.development      # Dev: localhost:8000
├── .env.production       # Prod: same domain proxy
├── vite.config.js        # Vite + dev proxy config
├── src/
│   ├── api/
│   │   └── client.js     # Centralized API client
│   ├── App.jsx           # Main React component
│   └── main.jsx          # Entry point
└── package.json

backend/
├── main.py               # FastAPI app entry point
├── requirements.txt      # Python dependencies
├── api/
│   ├── middleware.py     # Middleware configuration
│   └── routes/
│       ├── analyze.py    # /api/analyze endpoint
│       ├── query.py      # /api/query endpoint
│       ├── drift.py      # /api/drift endpoints
│       ├── graph.py      # /api/graph endpoint
│       └── audit.py      # /api/audit endpoint
└── core/
    ├── config.py         # Configuration
    ├── groq_client.py    # Groq LLM client
    └── models.py         # Data models
```

## Next Steps

1. Run both backend and frontend following Setup Instructions above
2. Test file upload → should see analysis pipeline run
3. Check Network tab in DevTools to verify all API calls succeed
4. Try NL Query feature with RAG backend
5. Review logs in terminals for any errors or debugging info
