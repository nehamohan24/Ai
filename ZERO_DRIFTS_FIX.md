# ⚡ Quick Fix: 0 Drifts Found

**Problem:** You analyzed files but got "0 drifts found"

**Cause:** Missing documentation files OR files are perfectly documented OR upload issue

---

## 🧪 Test It (30 seconds)

### Method 1: Browser

1. Open: `http://localhost:8000/api/debug/test-files`
2. Scroll down
3. Look for `"drifts": 3` or similar > 0

**Result:**
- ✅ If shows drifts > 0 → System works, your files are the issue
- ❌ If errors or drifts = 0 → Backend problem

### Method 2: PowerShell

```powershell
$result = Invoke-WebRequest -Uri http://localhost:8000/api/debug/test-files -Method POST
$result.Content | ConvertFrom-Json | Select-Object drifts_count, functions, code_files_count, doc_files_count
```

Should show numbers > 0.

---

## 🐛 Fix It (5 minutes)

### Problem: "0 Drifts" but Test Works

Your upload is missing something.

**Checklist:**

1. **Did you upload BOTH code AND docs?**
   - ✅ Upload code files (`.py`, `.js`, `.ts`)
   - ✅ Upload docs files (`.md`, `.txt`, `.rst`)
   - ❌ Only uploaded one type

2. **Are file names normal?**
   - ✅ `my_code.py`
   - ✅ `README.md`  
   - ❌ Files with spaces or special chars

3. **Do your Python files have functions?**
   ```python
   # ✅ Has function
   def add(a, b):
       return a + b
   
   # ❌ No functions
   x = 5
   y = 10
   ```

4. **Do your docs mention those functions?**
   ```markdown
   # ✅ Docs mention the function
   ## add(a, b)
   Adds two numbers
   
   # ❌ Docs don't mention it
   # Some random notes
   ```

### Solution

**Option A: Use Test Files**

Create these files and test:

**code.py**
```python
def greet(name):
    """Say hello to someone."""
    return f"Hi {name}"

def goodbye(name):
    # Forgot to add docstring!
    return f"Bye {name}"
```

**docs.md**
```markdown
# Functions

## greet(name)
Greets a person warmly.

## goodbye(name)
Says goodbye with different wording than code.
```

Save as code.py and docs.md, upload both → Should find drifts!

**Option B: Upload More Complete Repo**

- Include multiple `.py` files
- Include proper documentation (README.md, API.md, etc.)
- Make sure functions in code are documented in docs
- Ensure some mismatches exist (intentional for testing)

**Option C: Use Test Endpoint**

```bash
# Copy this into browser console:
fetch('http://localhost:8000/api/debug/test-files', {method: 'POST'})
  .then(r => r.json())
  .then(d => console.log(JSON.stringify(d, null, 2)))
```

This will show exactly what drifts were found.

---

## 🔍 Debug It (if still stuck)

### Check Backend is Actually Analyzing

**Terminal 1 (Backend):**
```
python main.py
```

When you upload files, you should see:
```
[CodeAgent] Found X functions...
[DocAgent] Loaded Y doc files...
[SyncAgent] Detected Z drifts...
```

If you don't see these → Backend not receiving files.

### Check Frontend is Sending Files

**F12 → Network → Upload files → Look for `/api/analyze` request**

Click it → Check "Request" section:
```
FormData {
  files: (3) [File, File, File]
}
```

Should see your file names listed.

### Check Response

**F12 → Network → Click `/api/analyze` → Response tab**

Should show:
```json
{
  "result": {...},
  "drifts": [list of drifts],
  "functions": [list of functions]
}
```

### Check API Directly

```bash
# Test the API with curl
curl http://localhost:8000/api/debug/models

# Should show:
# {
#   "status": "all_models_loaded",
#   "groq_api_key_set": true,
#   ...
# }
```

---

## ✅ Verify It Works

Once you fix it, you should see:

1. ✅ Analysis completes in 10-30 seconds
2. ✅ Dashboard shows `Drifts Found > 0`
3. ✅ Code ↔ Docs tab shows list of drifts
4. ✅ Knowledge Graph tab shows nodes
5. ✅ NL Query tab works

---

## Still Not Working?

Run full diagnostic:

```bash
# 1. Backend running?
curl http://localhost:8000/

# 2. Test endpoint works?
curl -X POST http://localhost:8000/api/debug/test-files

# 3. Models loaded?
curl http://localhost:8000/api/debug/models

# 4. Browser console (F12) has errors?
# Read any red text carefully

# 5. Backend terminal has errors?
# Look at terminal where "python main.py" runs
```

---

**See TROUBLESHOOTING.md for complete guide**
