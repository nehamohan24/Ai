# 🔧 Troubleshooting: "0 Drifts Found"

The analysis completed but found 0 drifts? This guide will help you debug and fix it.

---

## Quick Diagnosis

### Symptom: Analysis Complete but 0 Drifts Found

This doesn't necessarily mean the system isn't working. It means **no mismatches were detected between code and documentation**.

**Possible causes:**
1. ✗ Only code files uploaded (no documentation to compare)
2. ✗ Only documentation files uploaded (no code to check)
3. ✓ Code perfectly matches documentation (good job!)
4. ? System issue - need to verify

---

## Step 1: Check What Was Uploaded

### In Browser Console (F12)

Open DevTools and watch the Network tab when you upload files:

1. Press **F12** to open DevTools
2. Go to **Network** tab
3. Upload your files
4. Look for request to: `POST /api/analyze`
5. Click it and check the request body

**What you should see:**
```
FormData {
  files: [File, File, File, ...]
}
```

Look at the filenames - do you see both `.py` and `.md` files?

### Check Analysis Results

In your browser console, look at the response. You should see something like:

```json
{
  "result": {
    "total_files": 3,
    "functions": 5,
    "doc_coverage": 60,
    "drifts": 0
  },
  "drifts": [],
  "functions": [...]
}
```

**Key metrics to check:**
- `total_files`: Should be > 1
- `functions`: Should be > 0
- `drifts`: Should be > 0 (if you want to find mismatches)

---

## Step 2: Run Test Analysis

The system includes a **test endpoint** with sample files to verify everything works.

### Option A: Browser

1. Open a new tab: `http://localhost:8000/api/debug/test-files`
2. Click in your browser and press **Enter**
3. You should see test results with drifts found

### Option B: Command Line

```bash
curl -X POST http://localhost:8000/api/debug/test-files
```

**Expected output:**
```json
{
  "status": "test_analysis_complete",
  "drifts": 3,
  "functions": 3,
  "code_files_count": 1,
  "doc_files_count": 1
}
```

If this works, the system is fine. Your uploaded files just don't have drift.

---

## Step 3: What's Wrong With My Files?

### Scenario A: Only Code Files Uploaded

**Symptom:** 
- `code_files_count`: > 0
- `doc_files_count`: 0

**Fix:** Upload documentation files (`.md`, `.txt`)

**Example:**
```
❌ You uploaded:     example.py
✅ You should add:   README.md, docs.md, etc.
```

### Scenario B: Only Documentation Uploaded

**Symptom:**
- `code_files_count`: 0
- `doc_files_count`: > 0

**Fix:** Upload code files (`.py`, `.js`, `.ts`)

**Example:**
```
❌ You uploaded:     README.md
✅ You should add:   *.py, *.js files
```

### Scenario C: Both Types Uploaded But Wrong File Types

**Supported code extensions:**
- `.py` (Python)
- `.js` (JavaScript)
- `.ts` (TypeScript)
- `.java` (Java)
- `.go` (Go)

**Supported doc extensions:**
- `.md` (Markdown)
- `.txt` (Plain text)
- `.rst` (ReStructuredText)
- `.adoc` (AsciiDoc)
- `.pdf` (PDF files)

**Example of unsupported:**
```
❌ example.cpp (C++ not supported yet)
❌ example.rs (Rust not supported yet)
✅ example.py (Python is supported)
```

### Scenario D: No Functions Found in Code

**Symptom:**
- `code_files_count`: > 0
- `functions`: 0
- `drifts`: 0

**Possible causes:**
- Files are empty
- Files have syntax errors
- Code structure isn't recognized

**Fix:** Check your Python files are valid

```python
# ✅ This will be detected:
def my_function():
    """Do something."""
    pass

# ❌ This won't be detected:
# Just comments, no functions
```

---

## Step 4: Verify Backend Is Working

### Check Debug Endpoint

Visit: `http://localhost:8000/api/debug/models`

You should see:
```json
{
  "status": "all_models_loaded",
  "agents": {
    "CodeAgent": "✓",
    "DocAgent": "✓",
    "SyncAgent": "✓",
    ...
  },
  "groq_api_key_set": true
}
```

If `groq_api_key_set` is `false`, the backend can't analyze. Set GROQ_API_KEY in `.env` file.

### Check API Response

Visit: `http://localhost:8000/api/debug/upload-check`

You should see what file types are supported and troubleshooting tips.

---

## Step 5: Create Test Files With Known Drifts

Create these exact files to test:

### test_code.py
```python
def add(a, b):
    """Add two numbers together."""
    return a + b


def multiply(x, y):
    # No docstring - will be detected as undocumented
    return x * y


def divide(a, b):
    """Divide two numbers. Result is always an integer."""
    return a / b  # BUG: Actually returns float!
```

### test_docs.md
```markdown
# Math Functions

## add(a, b)
Adds two numbers.

## multiply(x, y) 
Returns the product of two numbers.

## divide(a, b)
Always performs integer division.
Result is rounded down.
Do NOT use with floats.
```

**Expected drifts:**
1. `multiply()` - No docstring in code
2. `divide()` - Docs say integer division, code does float division

Upload both files. You should see 2 drifts.

---

## Step 6: Check Browser Console for Errors

Press **F12** → **Console tab**

Look for any red error messages:

### Error: "Cannot reach backend"
- Backend not running
- Wrong port (should be 8000)
- Check `python main.py` terminal

### Error: "API error 422"
- Request format wrong
- File upload issue
- Try uploading smaller files

### Error: "API error 500"
- Backend crashed
- Check terminal where `python main.py` is running
- Look for Python error message

### Error: "CORS error"  
- Shouldn't happen in dev mode
- Restart backend: stop and do `python main.py` again

---

## Step 7: Check Backend Terminal

Look at the terminal where you ran `python main.py`

You should see logs like:
```
[CodeAgent] Found 3 functions in 1 files
[DocAgent] Loaded 1 documentation files
[SyncAgent] Detected 2 drifts
[GraphAgent] Built graph: 3 nodes, 2 edges
```

**If you see errors:**

```
ERROR: FileNotFoundError: ...
```
→ File upload failed, check file paths

```
ERROR: SyntaxError: ...
```
→ Python file has syntax error, fix it

```
ERROR: GROQ API error: ...
```
→ Groq API key issue or API down, verify .env file

---

## Step 8: Complete Diagnostic Checklist

Run through this checklist:

- [ ] Backend running on port 8000
  ```bash
  python main.py
  # Should show: Uvicorn running on http://0.0.0.0:8000
  ```

- [ ] Frontend running on port 5173
  ```bash
  cd frontend && npm run dev
  # Should show: Local: http://localhost:5173
  ```

- [ ] API responding
  ```bash
  curl http://localhost:8000/
  # Should show: {"status": "AI Doc Command Center running"}
  ```

- [ ] Test analysis works
  ```bash
  curl -X POST http://localhost:8000/api/debug/test-files | jq
  # Should return analysis with drifts: 3
  ```

- [ ] Models loaded
  ```bash
  curl http://localhost:8000/api/debug/models | jq
  # Should show groq_api_key_set: true
  ```

- [ ] Browser console clean
  - Open F12 → Console
  - Upload files
  - No red error messages

- [ ] Backend logs clear
  - Check terminal where python main.py runs
  - No error messages
  - Should show agent logs

---

## Common Fixes

### Fix 1: Reset Everything

```bash
# Stop backend (Ctrl+C)
# Stop frontend (Ctrl+C)

# Clear caches
rm -r frontend/node_modules
rm -r venv

# Reinstall
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

cd frontend  
npm install

# Restart
python main.py
# In new terminal:
npm run dev
```

### Fix 2: Clear Browser Cache

```
F12 → Application tab → Clear Site Data
Or:  Ctrl + Shift + Del → Clear browsing data
```

### Fix 3: Use Test Files

If your own files don't work, use the test endpoint first:

```bash
curl -X POST http://localhost:8000/api/debug/test-files
```

If test works but yours doesn't, your files are the issue.

### Fix 4: Combine All Files Into One Upload

Instead of uploading files separately:

1. Create a folder with all code + docs
2. Zip it up
3. Upload the ZIP

Backend will extract and analyze everything together.

### Fix 5: Check File Format

Make sure files are plain text, not binary:

```bash
# ✅ Good
file example.py  
# example.py: Python script, ASCII text

# ❌ Bad  
file example.pdf
# example.pdf: PDF document, version 1.4
# (Won't parse as code)
```

---

## When All Else Fails

### Get Detailed Logs

Add this to backend for debugging:

```python
# In main.py, before run_full_analysis():
import logging
logging.basicConfig(level=logging.DEBUG)
```

Restart: `python main.py`

Now you'll see very detailed logs for each step.

### Test With Minimal Example

Create these two files:

**min.py**
```python
def f():
    """Do."""
    pass
```

**min.md**
```markdown
## f()
Does something different.
```

Upload both. System should detect 1 drift.

If this works, your file structure is the issue.

### Ask for Help

Include in your report:
1. Output of: `curl -X POST http://localhost:8000/api/debug/test-files`
2. Output of: `curl http://localhost:8000/api/debug/models`
3. Backend terminal logs (copy last 20 lines)
4. Browser console errors (F12)
5. Your uploaded file names and types

---

## Success Indicators

You'll know it's working when you see:

1. ✅ Test analysis returns drifts > 0
2. ✅ Backend terminal shows agent logs
3. ✅ Browser console has no errors
4. ✅ Dashboard shows metrics > "0"
5. ✅ Upload files trigger progress screen
6. ✅ Analysis completes with results

---

**Still stuck? Check CONNECTION_VERIFICATION.md for more detailed troubleshooting.**
