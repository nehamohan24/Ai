# 🚀 Quick Start Guide

## One-Command Setup

Choose your platform:

### Windows (Command Prompt)
```cmd
start.bat
```

### Windows (PowerShell)
```powershell
.\start.ps1
```

This script will:
1. ✅ Create Python virtual environment
2. ✅ Install backend dependencies
3. ✅ Install frontend dependencies  
4. ✅ Start backend server (Terminal 1)
5. ✅ Start frontend dev server (Terminal 2)

---

## Manual Setup (If Quick Start Doesn't Work)

### Terminal 1: Backend

```bash
cd c:\Users\mohan\ai-doc-command-center

# Create virtual environment (first time only)
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Start backend
python main.py
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Terminal 2: Frontend

```bash
cd c:\Users\mohan\ai-doc-command-center\frontend

# Install dependencies (first time only)
npm install

# Start dev server
npm run dev
```

**Expected Output:**
```
➜  Local:   http://localhost:5173/
```

---

## Access the Application

Once both servers are running:

🌐 **Frontend**: http://localhost:5173/
- React UI with file upload
- Analysis dashboard
- Knowledge graph visualization
- NL query interface

⚙️ **Backend API**: http://localhost:8000/
- FastAPI with Swagger docs: http://localhost:8000/docs
- All endpoints prefixed with `/api/`

---

## Verify Connection

1. **Open DevTools** (F12)
2. **Go to Network tab**
3. **Upload files in frontend**
4. **Check that requests go to** `http://localhost:8000/api/analyze`
5. **Response should show** analysis results

---

## Troubleshooting

### "Port 8000 already in use"
```powershell
# Find what's using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID)
taskkill /PID <PID> /F

# Or change backend port in main.py:
# uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
```

### "npm not found"
- Install Node.js 18+ from https://nodejs.org/
- Restart terminal and try again

### "Python not found"
- Install Python 3.9+ from https://www.python.org/
- Add to PATH during installation
- Restart terminal and try again

### Frontend shows "Cannot reach backend"
1. Check backend terminal - should show "Uvicorn running on http://0.0.0.0:8000"
2. Manually visit http://localhost:8000/ in browser - should see `{"status": "AI Doc Command Center running"}`
3. Check browser console (F12) for exact error message
4. Try `curl http://localhost:8000/` from command line

### API request shows 422 error
- Ensure files are selected before clicking "Analyze Repository"
- Check file types are supported (.py, .js, .ts, .md, .txt, etc.)
- Look at backend terminal for detailed error

---

## Project Structure

```
AI Doc Command Center/
├── backend (Python + FastAPI)
│   ├── main.py ........................ Entry point - starts FastAPI server
│   ├── requirements.txt ............... Python dependencies
│   ├── api/
│   │   ├── routes/
│   │   │   ├── analyze.py ............ File upload & analysis
│   │   │   ├── query.py ............. NL Q&A
│   │   │   ├── drift.py ............. Code-doc drift detection
│   │   │   ├── graph.py ............. Knowledge graph
│   │   │   └── audit.py ............. Audit logging
│   │   └── middleware.py ............. CORS configuration
│   └── agents/, core/, rag/, ingestion/, storage/
│
├── frontend (React + Vite)
│   ├── src/
│   │   ├── api/
│   │   │   └── client.js ............ Centralized API client
│   │   ├── App.jsx .................. Main React component
│   │   └── main.jsx ................. Entry point
│   ├── vite.config.js ............... Vite config + dev proxy
│   ├── .env.development ............. Dev API URL (localhost:8000)
│   ├── .env.production .............. Prod API URL (same domain)
│   ├── package.json ................. Node dependencies
│   └── index.html ................... HTML template
│
├── FRONTEND_BACKEND_SETUP.md ......... Detailed setup guide (this file)
├── start.bat ......................... Quick start script (CMD)
├── start.ps1 ......................... Quick start script (PowerShell)
└── README.md ......................... Project documentation
```

---

## Architecture

```
┌─────────────────────────────┐
│   Frontend (React + Vite)    │
│   http://localhost:5173      │
│                              │
│  ├─ File Upload UI           │
│  ├─ Analysis Dashboard       │
│  ├─ Knowledge Graph Viz      │
│  └─ NL Query Interface       │
└──────────────┬──────────────┘
               │ HTTP + JSON
               │ (Vite proxy in dev)
               ↓
┌──────────────────────────────┐
│   Backend (FastAPI)          │
│   http://localhost:8000      │
│                              │
│  ├─ /api/analyze             │
│  ├─ /api/query               │
│  ├─ /api/drift               │
│  ├─ /api/graph               │
│  └─ /api/audit               │
│                              │
│  ├─ Vector DB (ChromaDB)     │
│  ├─ Knowledge Graph (GraphX) │
│  ├─ LLM (Groq llama3-70b)    │
│  └─ Multi-Agent System       │
└──────────────────────────────┘
```

---

## Frontend-Backend Communication

### Configuration

**Development** (`.env.development`):
- Frontend at: `http://localhost:5173`
- Backend at: `http://localhost:8000`
- API requests proxied through Vite

**Production** (`.env.production`):
- Frontend & backend on same domain
- API requests to `/api/` (same-origin)

### Request Flow

```javascript
// src/api/client.js
const API_URL = import.meta.env.VITE_API_URL
// Dev:  "http://localhost:8000/api"
// Prod: "/api"

// Example: Upload files
POST /api/analyze
  → FormData with files
  → Backend processes
  → Returns: { result, knowledge_graph, test_stubs, audit_log }

// Example: Query
POST /api/query
  → { question: string, history: array }
  → RAG + Groq LLM
  → Returns: { answer, sources }
```

---

## Development Workflow

### Making Changes

**Backend** (auto-reload):
1. Edit file in `api/routes/` or `agents/`
2. FastAPI auto-reloads (check main.py terminal)
3. Changes take effect immediately

**Frontend** (fast refresh):
1. Edit file in `src/`
2. Vite hot-reloads (HMR)
3. Browser updates automatically
4. State preserved in most cases

### Debugging

**Browser DevTools** (F12):
- Network tab → See all API requests/responses
- Console tab → Frontend errors
- Application tab → Local storage, cookies

**Backend Logs**:
- Terminal where `python main.py` runs
- Shows all requests, errors, LLM outputs
- Add `print()` statements for debugging

### Testing

```bash
# Backend unit tests
pytest tests/

# Frontend type checking
npm run lint
```

---

## Common Development Tasks

### Change API Port
Edit `main.py`:
```python
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)  # ← Change 8000 to 8001
```

### Change Frontend Port
Edit `vite.config.js`:
```javascript
export default defineConfig({
  server: {
    port: 5174,  // ← Change 5173 to 5174
  },
})
```

### Disable Auto-Reload (Backend)
Edit `main.py`:
```python
uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)  # ← Change True to False
```

### Install New Backend Package
```bash
pip install package-name
pip freeze > requirements.txt  # Update requirements
```

### Install New Frontend Package
```bash
cd frontend
npm install package-name
npm install --save-dev package-name-dev  # For dev dependencies
```

---

## Next Steps

1. ✅ Run `start.bat` or `start.ps1`
2. ✅ Wait for both terminals to show "running"
3. ✅ Open http://localhost:5173 in browser
4. ✅ Upload code + documentation files
5. ✅ Watch the multi-agent analysis pipeline
6. ✅ Explore dashboard, drift detection, query interface

---

## Need Help?

- **Backend error?** Check terminal where `python main.py` runs
- **Frontend error?** Check browser console (F12)
- **Can't connect?** Verify both servers running, check ports not blocked
- **Setup stuck?** Try manual setup steps above, check Python/Node versions

**Happy analyzing! 🚀**
