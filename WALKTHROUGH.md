# 📖 Complete Walkthrough Guide

A step-by-step guide to using the **AI Documentation Command Center** from launch to analysis.

---

## Table of Contents

1. [Getting Started](#getting-started)
2. [Launching the Application](#launching-the-application)
3. [Understanding the Upload Screen](#understanding-the-upload-screen)
4. [Uploading Files](#uploading-files)
5. [Analysis Pipeline](#analysis-pipeline)
6. [Dashboard Overview](#dashboard-overview)
7. [Exploring Features](#exploring-features)
8. [Tips & Tricks](#tips--tricks)

---

## Getting Started

### What is AI Doc Command Center?

The **AI Documentation Command Center** is an intelligent system that:
- 📂 Analyzes your code repository
- 📄 Compares it with documentation
- 🔍 Detects documentation drift (mismatches)
- 🌐 Builds a knowledge graph
- 🤖 Answers natural language questions via RAG
- 🛡️ Identifies safety issues
- 🧪 Generates test stubs

### Prerequisites

You have:
- Python 3.9+ installed
- Node.js 18+ installed
- This project at: `c:\Users\mohan\ai-doc-command-center`

---

## Launching the Application

### Step 1: Start Both Servers

#### Option A: Quick Start (Fastest)

Run in your command prompt or PowerShell:

**Command Prompt:**
```cmd
cd c:\Users\mohan\ai-doc-command-center
start.bat
```

**PowerShell:**
```powershell
cd c:\Users\mohan\ai-doc-command-center
.\start.ps1
```

Two new terminals will open automatically. Both servers will launch.

#### Option B: Manual Start (If Quick Start Doesn't Work)

**Terminal 1 - Start Backend:**
```powershell
cd c:\Users\mohan\ai-doc-command-center
.\venv\Scripts\Activate.ps1
python main.py
```

Wait for output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

**Terminal 2 - Start Frontend:**
```powershell
cd c:\Users\mohan\ai-doc-command-center\frontend
npm run dev
```

Wait for output:
```
➜  Local:   http://localhost:5173/
```

### Step 2: Open Your Browser

Navigate to: **http://localhost:5173/**

You should see the upload screen with the AI Doc Command Center logo.

---

## Understanding the Upload Screen

### Layout Breakdown

```
┌─────────────────────────────────────────────────────────────┐
│                          ⬡                                  │
│       AI Documentation Command Center                        │
│   Upload your code repository and documentation files        │
│   — analysed by your local Groq backend                      │
└─────────────────────────────────────────────────────────────┘

┌──────────────────────┐         ┌──────────────────────┐
│  📂 Code Repository  │         │  📄 Documentation    │
│  Drag & drop or      │         │  Drag & drop or      │
│  browse              │         │  browse              │
│  (.py .js .ts ...)   │         │  (.md .txt .pdf ...) │
├──────────────────────┤         ├──────────────────────┤
│ Upload File | ZIP    │         │ Upload File | ZIP    │
└──────────────────────┘         └──────────────────────┘

Code files: 0     |     Doc files: 0     |     Total: 0

🔌 Backend Connection
Connecting to http://localhost:8000 — make sure your FastAPI backend is running:
$ python main.py

                    🚀 Analyze Repository
         Upload at least one file to begin
```

### Key Elements

| Element | Purpose |
|---------|---------|
| **Code Repository** | Drop your `.py`, `.js`, `.ts`, `.java`, `.go`, etc. files here |
| **Documentation** | Drop your `.md`, `.txt`, `.rst`, `.pdf` files here |
| **Upload ZIP** | Bulk upload multiple files at once |
| **Counter** | Shows file counts in real-time |
| **Backend Status** | Reminds you backend must be running |
| **Analyze Button** | Disabled until you upload files |

---

## Uploading Files

### Scenario 1: Individual Files

1. **Add Code Files**
   - Click the Code Repository box (or drag & drop)
   - Select one or more `.py` or `.js` files
   - Files appear in a list below the box
   - Can remove files individually with the × button

2. **Add Documentation Files**
   - Click the Documentation box
   - Select `.md` or `.txt` files
   - Files appear in a list

3. **Verify**
   - Counter shows: "Code: X | Doc: Y | Total: Z"
   - ✓ Ready — files will be sent to your FastAPI backend

### Scenario 2: Upload ZIP

If you have many files in a ZIP archive:

1. In either drop zone, click **"Upload ZIP"** button
2. Select your `.zip` file
3. Files are extracted and added to the appropriate category

### Scenario 3: Drag & Drop

1. Open file explorer with your code directory
2. Drag `.py` or `.md` files directly into the respective boxes
3. Files instantly appear in the list

### Example Files to Use

Create test files to try:

**test_code.py**
```python
def calculate_sum(a, b):
    """Calculate the sum of two numbers."""
    return a + b

def multiply(x, y):
    # TODO: Add documentation
    return x * y
```

**test_docs.md**
```markdown
# API Documentation

## calculate_sum(a, b)
Adds two numbers together.
Returns: integer

## multiply(x, y)
Multiplies two values. Only works with numbers.
```

Notice: `multiply()` has no docstring but is documented. `calculate_sum()` is documented but drift detected!

---

## Analysis Pipeline

### Step 1: Start Analysis

1. Upload files (see above)
2. Click **"🚀 Analyze Repository"** button
3. Frontend sends files to FastAPI backend

### Step 2: Progress Screen

You'll see the multi-agent analysis pipeline in real-time:

```
🤖
Running multi-agent pipeline…
LangGraph · Groq (llama3-70b) · ChromaDB · NetworkX

📂  Sending X code files to backend              ✓
📄  Processing Y documentation files             ✓
🔍  CodeAgent: extracting functions via AST      ✓
⇄   SyncAgent: cross-referencing code ↔ docs    ↓ (in progress)
⚠️  Detecting documentation drift
🌐  GraphAgent: building NetworkX knowledge graph
🛡️  SafetyAgent: scanning for risky patterns
✨  ReviewerAgent: compiling final report

[████████──────────────────────] 40% complete
```

### Step 3: Processing Steps

| Icon | Agent | What It Does |
|------|-------|------------|
| 📂 | Upload | Sends files to backend |
| 📄 | Parser | Extracts code structure & docs |
| 🔍 | CodeAgent | Analyzes functions via AST |
| ⇄ | SyncAgent | Matches code ↔ documentation |
| ⚠️ | DriftAgent | Detects mismatches |
| 🌐 | GraphAgent | Builds knowledge graph |
| 🛡️ | SafetyAgent | Finds risky code patterns |
| ✨ | Reviewer | Creates final report |

### Expected Duration

- **Typical**: 10-30 seconds
- **Large repo**: Up to 2 minutes
- **With PDFs**: Slightly longer

### What's Happening Behind the Scenes

1. **Backend receives files** → Stores in temp directory
2. **Code parsing** → AST extraction, function discovery
3. **Doc parsing** → Markdown/PDF text extraction
4. **Cross-reference** → Maps functions to documentation
5. **Drift detection** → Identifies mismatches
6. **Graph building** → Creates NetworkX knowledge graph
7. **Safety scanning** → Checks for security issues
8. **ChromaDB indexing** → Stores in vector database for RAG

---

## Dashboard Overview

### Main Dashboard Screen

```
┌─────────────────────────────────────────────────────────────┐
│ ⬡ AI Doc Command Center    ● ANALYZED    ↑ New Repo        │
│ repo · Python · 12 files · Groq llama3-70b                  │
├─────────────────────────────────────────────────────────────┤
│ ⬡ Dashboard | ⇄ Code ↔ Docs | ◎ Graph | ✦ Query | ⬕ Tests │
├─────────────────────────────────────────────────────────────┤

✦ AI SUMMARY
Your codebase contains X functions organized into Y modules. 
Documentation coverage is Z%. Key findings...

⇄ CODE vs DOCUMENTATION  
Found 5 areas where code and docs don't match. 2 are high priority.

┌──────────────────────────────────────────────────────────────┐
│  📄        ⚠️         🔴        📁        🛡️       🧪        │
│Doc Coverage Drift Score Drifts Found Total Files Safety Test │
│   85%        7.2       4         12       2        3         │
│                                                               │
│┌──────────────────────────────────────────────────────────┐ │
││ 🤖 Agent Activity    │ 📊 Module Coverage               │ │
││                      │                                   │ │
││ [CodeAgent] Extracted functions from 8 Python files    │ │
│└──────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

### Key Metrics

| Metric | Meaning |
|--------|---------|
| **Doc Coverage** | % of functions with documentation |
| **Drift Score** | How misaligned code and docs are (0-10) |
| **Drifts Found** | Number of detected mismatches |
| **Total Files** | Source files analyzed |
| **Safety Issues** | Potential security problems |
| **Test Stubs** | Generated unit test templates |

---

## Exploring Features

### Tab 1: Dashboard 📊

**What You See:**
- AI-generated summary of your codebase
- Key metrics and statistics
- Module coverage breakdown
- Agent activity log
- Overall health status

**What To Do:**
- Read the summary for insights
- Check metrics to identify priorities
- Review agent activity for what was analyzed

### Tab 2: Code ↔ Docs ⇄

**What You See:**
- List of detected documentation drifts
- Each drift shows:
  - Function name
  - Severity (High/Medium/Low)
  - Code vs documentation
  - Approval status

**Example Drift:**
```
┌─────────────────────────────────────────────────────────────┐
│ calculate_sum() in utils/math.py  [High Severity]          │
│                                                              │
│ ◈ CODE                    📄 DOCS SAY                        │
│ def calculate_sum(a, b):  This function only adds          │
│   Returns: int             numbers, never subtracts.        │
│   (actually can subtract)  Maximum values: 1000             │
│                                                              │
│ [✓ Accept Fix]  [✗ Reject]                                 │
└─────────────────────────────────────────────────────────────┘
```

**What To Do:**
1. Read each drift
2. Click ✓ to accept the fix (doc should be updated)
3. Click ✗ if documentation is correct and code is wrong
4. System logs your decisions for audit trail

### Tab 3: Knowledge Graph 🌐

**What You See:**
- Visual graph with nodes and edges
- Each node represents:
  - 📈 **File** (purple hexagon)
  - **ƒ** Function (cyan circle)
  - **◈** Documentation (magenta)
- Yellow nodes = drifted items
- Click any node for details

**Example:**
```
         main.py
            |
      ┌─────┼─────┐
      |     |     |
   fetch()  ↔   api.md
                  |
              [DRIFTED]

Legend:
● File  ● Function  ● Doc  ● Drifted
```

**What To Do:**
1. Click a node to see details in right panel
2. View its connections and relationships
3. Identify central/important nodes
4. Check for drifted items (yellow)

### Tab 4: NL Query ✦

**What You See:**
- Chat-style interface
- Suggested questions to ask
- Your question history
- AI responses backed by RAG

**How It Works:**
1. Type or select a suggested question
2. Backend queries ChromaDB vector database
3. Groq LLM generates answer
4. Sources are cited

**Example Questions:**
- "What functions are undocumented?"
- "Where does the doc contradict the code?"
- "What are the biggest risks?"
- "Which files have the most drift?"

**What To Do:**
1. Click a suggested question OR type your own
2. Press Enter or click "Ask ✦"
3. Wait for response (1-5 seconds)
4. Review sources cited
5. Ask follow-up questions

### Tab 5: Tests & Safety 🛡️

**What You See:**
- Function inventory with documentation status
- Generated test stubs (pytest format)
- Safety issues found
- Recommendations

**Components:**

**Functions Inventory:**
```
calculate_sum() (utils/math.py)
├─ Docs ✓ [Green]
├─ No Drift

multiply(x, y) (utils/math.py)
├─ No Docs [Red]
├─ Drift ⚠️

divide(a, b) (utils/math.py)
├─ Docs ✓ [Green]
├─ Drift ⚠️
└─ Potential division by zero [HIGH]
```

**Generated Test Stub:**
```python
def test_calculate_sum():
    """Test calculate_sum function."""
    # Test basic addition
    assert calculate_sum(2, 3) == 5
    
    # Test negative numbers
    assert calculate_sum(-2, -3) == -5
    
    # Test edge cases
    assert calculate_sum(0, 0) == 0

def test_multiply():
    """Test multiply function."""
    # TODO: Add tests
    pass
```

**Safety Issues:**
```
🚫 Division by zero in divide()
   Potential risk: HIGH
   File: utils/math.py:15
   
🚫 SQL injection vulnerability in query_db()
   Potential risk: CRITICAL
   File: db/queries.py:42
```

**What To Do:**
1. Review which functions lack documentation
2. Copy test stubs into your project
3. Fill in TODOs with actual test logic
4. Address safety issues (high priority)

### Tab 6: Audit Trail ☰

**What You See:**
- Complete log of all decisions
- Agent actions recorded
- Timestamps and decision types
- Decision outcomes

**Example Audit Log:**
```
| Agent          | Action                      | Decision  | Type |
|────────────────────────────────────────────────────────────────|
| CodeAgent      | Extracted 12 functions      | Done      | Auto |
| SyncAgent      | Cross-referenced docs       | Approved  | Auto |
| DriftAgent     | Found 4 mismatches          | Done      | Auto |
| GraphAgent     | Built knowledge graph       | Done      | Auto |
| SafetyAgent    | Scanned for issues          | Done      | Auto |
| ReviewerAgent  | Compiled report             | Done      | Auto |
| [User]         | Approved drift #1           | Approved  | Manual |
| [User]         | Rejected drift #2           | Rejected  | Manual |
```

**What To Do:**
1. Export for compliance records
2. Review decision history
3. Identify patterns in findings
4. Track agent performance

---

## Tips & Tricks

### 💡 Pro Tips

**Tip 1: Start Small**
- Test with 2-3 files first
- Verify system works
- Then upload entire codebase

**Tip 2: Organize Your Files**
- Keep `.md` docs in `docs/` folder
- Keep code in `src/` folder
- Use meaningful file names
- System learns from structure

**Tip 3: Use Query Suggestions**
- Don't know what to ask?
- Click pre-written suggestions
- Learn by example
- Then ask custom questions

**Tip 4: Cross-Reference Drifts and Graph**
- See drift in "Code ↔ Docs" tab
- Open "Knowledge Graph" tab
- Find same node to see connections
- Understand why it drifted

**Tip 5: Understand Severity Levels**

| Severity | Meaning | Action |
|----------|---------|--------|
| **HIGH** | Critical mismatch | Update docs/code immediately |
| **MEDIUM** | Important mismatch | Fix soon |
| **LOW** | Minor mismatch | Can be fixed later |

**Tip 6: Safety Issues Priority**

| Severity | Examples | Action |
|----------|----------|--------|
| **CRITICAL** | SQL injection, auth bypass | Fix NOW |
| **HIGH** | Unchecked input, division by zero | Fix this week |
| **MEDIUM** | Missing validation | Fix soon |
| **LOW** | Code style, documentation gaps | Nice to have |

### 🔄 Workflow Examples

#### Workflow 1: Small Personal Project

1. Upload 5-10 code files + README.md
2. Review Dashboard summary
3. Check top drifts in Code ↔ Docs tab
4. Fix documentation issues
5. Re-upload to verify improvements
6. Use generated test stubs for testing

#### Workflow 2: Large Team Project

1. Upload entire codebase
2. Review metrics (Doc Coverage %)
3. Export audit log for team lead
4. Discuss drifts in Code ↔ Docs tab
5. Assign experts to fix safety issues
6. Schedule follow-up analysis after fixes

#### Workflow 3: Code Review

1. Before review, analyze feature branch
2. Check for documentation drifts
3. Use AI to summarize changes
4. Ask natural language questions
5. Verify safety issues addressed
6. More informed code review meeting

#### Workflow 4: Documentation Audit

1. Upload documentation files only
2. Ask "What's not documented?"
3. Cross-check with Code ↔ Docs tab
4. Identify coverage gaps
5. Plan documentation improvements
6. Re-analyze after updates

### 🐛 Troubleshooting During Walkthrough

**Issue: Backend not responding**
- Check terminal where `python main.py` runs
- Should show: `Uvicorn running on http://0.0.0.0:8000`
- If not, start backend first

**Issue: Files not uploading**
- Check file types are supported
- Verify files aren't locked by another app
- Try clicking "Upload File" instead of drag-drop
- Check browser console (F12) for errors

**Issue: Analysis stuck**
- Give it more time (can take 1-2 minutes for large repos)
- Check backend terminal for progress
- If totally stuck after 5 minutes, restart

**Issue: Results look incomplete**
- Ensure you uploaded BOTH code AND docs files
- If only code uploaded, some features (like drift) won't appear
- Check that file types are supported

**Issue: NL Query not working**
- Ensure backend is fully finished analyzing
- Check at least one doc file was analyzed
- Try suggested questions first
- Verify browser console has no errors

### 📊 What Each Feature Tells You

| Feature | Tells You | Use For |
|---------|-----------|---------|
| **Doc Coverage %** | How well-documented is your code | Setting documentation goals |
| **Drift Score** | How misaligned code and docs are | Prioritizing fixes |
| **Knowledge Graph** | How code is structured | Understanding architecture |
| **Safety Issues** | What security risks exist | Security audit |
| **Test Stubs** | Which functions need tests | Test coverage improvement |
| **NL Query** | Specific questions about codebase | Knowledge discovery |
| **Audit Trail** | What was found and decided | Compliance & history |

### 🎯 Next Steps After Walkthrough

1. **Fix Drifts**
   - Review Code ↔ Docs tab findings
   - Update documentation or code
   - Re-upload to verify

2. **Add Tests**
   - Copy test stubs from Tests tab
   - Implement actual test logic
   - Run with pytest

3. **Address Safety Issues**
   - Prioritize by severity
   - Fix critical issues immediately
   - Update code

4. **Re-analyze**
   - After fixes, re-upload
   - Check metrics improved
   - Verify drifts reduced

5. **Integrate Into Workflow**
   - Run analysis on pull requests
   - Check metrics in CI/CD
   - Use as code review tool

---

## Example Walkthrough Session

### You Have This Code

**math_utils.py**
```python
def add(x, y):
    """Add two numbers."""
    return x + y

def subtract(x, y):
    # No docstring!
    return x - y

def divide(x, y):
    """Divide two numbers.
    
    Returns the result of division.
    """
    return x / y  # Can crash with ZeroDivisionError
```

**docs.md**
```markdown
# Math Module

## add(x, y)
Adds two numbers together.

## subtract(x, y)
Subtracts y from x. Be careful with negatives!

## divide(x, y)
Performs integer division only. 
Result is always rounded down.
Do NOT use with floats.
```

### Step-by-Step Session

1. **Upload Files**
   - Drag math_utils.py to Code box
   - Drag docs.md to Docs box
   - Click "Analyze Repository"

2. **See Progress Screen**
   - Watch agents extracting and analyzing
   - Takes ~10 seconds

3. **View Dashboard**
   - Doc Coverage: 66% (2 of 3 documented)
   - Drift Score: 7.8 (high!)
   - Drifts Found: 2

4. **Check Drifts**
   - Drift #1: `divide()` - Code allows floats, docs say integers
   - Drift #2: `subtract()` - No docstring in code, but documented

5. **Review Graph**
   - See math_utils.py as central node
   - Three functions connected
   - divide() shows yellow (drifted)

6. **Ask Questions**
   - Q: "What functions are undocumented?"
   - A: "The subtract() function has no docstring..."
   - Q: "What are the biggest risks?"
   - A: "divide() can crash with ZeroDivisionError..."

7. **Check Safety**
   - Found: "Potential division by zero in divide()"
   - Severity: HIGH

8. **Make Decisions**
   - For Drift #1: Click ✗ (code is more flexible than docs)
   - For Drift #2: Click ✓ (should add docstring)

9. **Export Results**
   - Copy test stubs to pytest file
   - Export audit log
   - Note: Doc coverage: 66%, Safety issues: 1

10. **Next Steps**
    - Add docstring to subtract()
    - Add try-except to divide()
    - Re-upload to verify improvements

---

## Glossary

| Term | Meaning |
|------|---------|
| **Drift** | Mismatch between code behavior and documentation |
| **RAG** | Retrieval Augmented Generation (search + LLM) |
| **AST** | Abstract Syntax Tree (code structure) |
| **ChromaDB** | Vector database for semantic search |
| **Groq** | Fast LLM inference provider |
| **LangGraph** | Multi-agent orchestration framework |
| **NetworkX** | Graph data structure library |
| **Vector embedding** | Numerical representation of text meaning |
| **CORS** | Cross-Origin Resource Sharing (browser security) |
| **FastAPI** | Modern Python web framework |

---

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| **Enter** | Send NL query |
| **Ctrl + Enter** | Also sends query |
| **Tab** | Switch to next dashboard tab |
| **F12** | Open browser dev tools (for debugging) |
| **Ctrl + Shift + K** | Clear browser console |

---

**Ready to get started? Run `start.bat` and follow the steps above!** 🚀
