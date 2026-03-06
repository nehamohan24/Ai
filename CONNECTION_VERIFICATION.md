# 🔍 Connection Verification Checklist

Use this checklist to verify your frontend-backend connection is working properly.

## ✅ Prerequisites

- [ ] Python 3.9+ installed (`python --version`)
- [ ] Node.js 18+ installed (`node --version`)
- [ ] Git installed (`git --version`)
- [ ] Workspace path: `c:\Users\mohan\ai-doc-command-center`

## ✅ Backend Verification

### 1. Backend Server Running

Terminal showing:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

Command to verify:
```powershell
Invoke-WebRequest -Uri http://localhost:8000/ | ConvertTo-Json
```

Expected response:
```json
{
  "status": "AI Doc Command Center running"
}
```

- [ ] Backend server is running
- [ ] Port 8000 is accessible
- [ ] Health check endpoint responds

### 2. API Endpoints

Check each endpoint with:
```powershell
Invoke-WebRequest -Uri http://localhost:8000/docs
```

Should show Swagger UI with all endpoints:
- `/api/analyze` (POST)
- `/api/query` (POST)
- `/api/drift` (GET, POST)
- `/api/graph` (GET)
- `/api/audit` (GET)

- [ ] Swagger docs accessible at `/docs`
- [ ] All API endpoints listed
- [ ] CORS headers present

### 3. Backend Dependencies

Check installed packages:
```powershell
pip list | findstr -E "fastapi|uvicorn|chromadb|groq"
```

Required packages:
- fastapi
- uvicorn
- chromadb
- groq (or openai)
- langgraph
- llama-index

- [ ] All required packages installed
- [ ] No import errors in main.py terminal
- [ ] Backend running without errors

## ✅ Frontend Verification

### 1. Frontend Server Running

Terminal showing:
```
➜  Local:   http://localhost:5173/
```

- [ ] Vite dev server running
- [ ] Port 5173 is accessible
- [ ] No build errors

### 2. Frontend Build

Check app loads:
```powershell
Invoke-WebRequest -Uri http://localhost:5173/ -Headers @{"User-Agent"="Mozilla/5.0"}
```

Should return HTML page with React app.

- [ ] http://localhost:5173 loads without errors
- [ ] HTML contains React app
- [ ] No console errors (F12)

### 3. Environment Configuration

Check environment file:
```powershell
Get-Content frontend\.env.development
```

Expected:
```
VITE_API_URL=http://localhost:8000/api
```

- [ ] .env.development exists
- [ ] VITE_API_URL points to backend
- [ ] Environment variables loaded (check in browser DevTools: F12 → Console → `import.meta.env`)

### 4. API Client Module

Check API client exists:
```powershell
Test-Path frontend\src\api\client.js
```

Expected: `True`

```powershell
Get-Content frontend\src\api\client.js | Select-String "export default"
```

Should show exported functions.

- [ ] API client module exists at `src/api/client.js`
- [ ] Has exported functions (apiFetch, uploadFiles, etc.)
- [ ] No syntax errors

## ✅ Network Communication

### 1. Browser Network Analysis

**Steps:**
1. Open http://localhost:5173 in browser
2. Open DevTools (F12)
3. Go to "Network" tab
4. Refresh page (F5)
5. Look for failed requests (red × icons)

- [ ] No failed requests (red ×)
- [ ] All resources load (JS, CSS, fonts)
- [ ] No CORS errors in console
- [ ] No "Cannot reach backend" errors

### 2. API Request Test

**Steps:**
1. In DevTools Console, run:
```javascript
fetch('http://localhost:8000/').then(r => r.json()).then(console.log)
```

Expected output:
```javascript
{status: 'AI Doc Command Center running'}
```

- [ ] API request succeeds
- [ ] Status code is 200
- [ ] Response is valid JSON

### 3. Upload Test

**Steps:**
1. Go to http://localhost:5173
2. Drag & drop a test file (.py, .md, etc.)
3. Click "Analyze Repository"
4. Watch DevTools Network tab
5. Look for POST to `/api/analyze`

Check the request:
- [ ] POST to `http://localhost:8000/api/analyze` (or `/api/analyze` if proxied)
- [ ] Request has FormData with files
- [ ] Response status is 200
- [ ] Response contains analysis result

Check DevTools console:
- [ ] No errors (red ×)
- [ ] No "Failed to fetch" errors
- [ ] No CORS errors

### 4. Frontend Console Check

In DevTools Console, check:
```javascript
// Should show API URL
console.log(import.meta.env.VITE_API_URL)
// Expected: http://localhost:8000/api

// Should show loaded
console.log(window.React !== undefined)
// Expected: true
```

- [ ] VITE_API_URL is set correctly
- [ ] React loaded (check `window.React`)
- [ ] No module loading errors

## ✅ Vite Proxy Configuration

Check proxy is configured:
```powershell
Get-Content frontend\vite.config.js
```

Should contain:
```javascript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
      rewrite: (path) => path.replace(/^\/api/, '/api'),
    },
  },
}
```

- [ ] Vite proxy configured for `/api`
- [ ] Target is `http://localhost:8000`
- [ ] Proxy works (requests go to backend)

## ✅ CORS Configuration

Backend CORS enabled:
```python
# main.py should contain:
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

- [ ] CORS middleware added in main.py
- [ ] Allow origins includes frontend domain (or "*")
- [ ] No "blocked by CORS" errors

## ✅ End-to-End Test

### Complete Workflow

1. **Start Backend**
   ```powershell
   cd c:\Users\mohan\ai-doc-command-center
   .\venv\Scripts\Activate.ps1
   python main.py
   ```
   - [ ] Backend running, no errors

2. **Start Frontend**
   ```powershell
   cd c:\Users\mohan\ai-doc-command-center\frontend
   npm run dev
   ```
   - [ ] Frontend running, no errors

3. **Test Upload**
   - Go to http://localhost:5173
   - Create test file `test.py`:
     ```python
     def hello_world():
         """Say hello."""
         print("Hello!")
     ```
   - Create test file `test.md`:
     ```markdown
     # Test Documentation
     This is test documentation.
     ```
   - Upload both files
   - Click "Analyze Repository"
   - [ ] Files upload successfully
   - [ ] Analysis starts (see progress screen)
   - [ ] Analysis completes (dashboard loads)

4. **Verify Results**
   - Dashboard shows metrics
   - Knowledge graph displays nodes/edges
   - Can click graph nodes
   - Can ask NL queries
   - Results display in chat

   - [ ] Dashboard loads with data
   - [ ] Knowledge graph renders
   - [ ] NL query works
   - [ ] All UI elements interactive
   - [ ] No console errors

## 📊 Diagnostic Commands

If something isn't working, run these:

```powershell
# Check if ports are in use
netstat -ano | findstr :8000
netstat -ano | findstr :5173

# Check if services are running
Get-Process python | Where-Object {$_.ProcessName -like "*python*"}
ps aux | grep node

# Test backend connectivity
Test-NetConnection -ComputerName localhost -Port 8000

# Test frontend connectivity
Test-NetConnection -ComputerName localhost -Port 5173

# Check logs (capture last 20 lines)
Get-EventLog Application -Newest 20 | Format-Table

# Verify Python environment
python -m site
pip show fastapi

# Verify Node environment
npm list -g
npm list (in frontend directory)
```

## ✅ Success Criteria

All of the following should be true:

- ✨ Backend server running on port 8000
- ✨ Frontend dev server running on port 5173
- ✨ API endpoint `/api/analyze` responds
- ✨ DevTools shows no errors
- ✨ File upload completes successfully
- ✨ Backend receives analysis request
- ✨ Frontend displays analysis results
- ✨ Knowledge graph visualizes correctly
- ✨ NL query interface works
- ✨ No CORS errors or connection failures

## ⚠️ Common Issues & Fixes

### Port Already In Use
```powershell
# Find what's using the port
netstat -ano | findstr :8000

# Kill the process (replace PID)
taskkill /PID 12345 /F

# Or use different port in main.py or vite.config.js
```

### Dependencies Missing
```powershell
# Reinstall all dependencies
pip install -r requirements.txt --force-reinstall
cd frontend && npm install --legacy-peer-deps
```

### Stale Module Cache
```powershell
# Clear caches
pip cache purge
npm cache clean --force
rm frontend/node_modules -r
npm install
```

### Request Blocked by Proxy
- Check frontend `.env.development` has correct URL
- Verify Vite proxy config in `vite.config.js`
- Restart dev server: `npm run dev`

### Timeout on Upload
- Backend might be slow on first analysis
- Check backend terminal for errors
- Try with smaller files first

## 🆘 Getting Help

If verification fails:

1. **Check the logs** - Backend terminal and browser console (F12)
2. **Run diagnostic commands** above to identify issue
3. **Check FRONTEND_BACKEND_SETUP.md** for detailed documentation
4. **Review error messages** - they often indicate exact problem
5. **Try manual setup** - sometimes Quick Start has platform-specific issues

---

**Last Updated**: March 2025
**Status**: Ready for production integration testing
