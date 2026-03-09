import { useState, useEffect, useRef, useCallback } from "react";
import { apiFetch, uploadFiles } from "./api/client";

const ELECTRIC = "#6454f0";
const CYAN = "#6ee2f5";
const GREEN = "#00FF9C";
const RED = "#FF4D6D";
const YELLOW = "#FFD60A";
const BG = "black";
const CARD = "#111827";
const BORDER = "#1E2A3A";

// ── Global Reset ───────────────────────────────────────────────
const GlobalStyle = () => (
  <style>{`
    *, *::before, *::after { margin: 0; padding: 0; box-sizing: border-box; }
    html, body, #root { height: 100%; width: 100%; overflow: hidden; background: ${BG}; }
    ::-webkit-scrollbar { width: 4px; height: 4px; }
    ::-webkit-scrollbar-track { background: ${BG}; }
    ::-webkit-scrollbar-thumb { background: ${BORDER}; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: ${ELECTRIC}; }
    @keyframes spin { to { transform: rotate(360deg) } }
  `}</style>
);

// ── UI primitives ──────────────────────────────────────────────
const Card = ({ children, style = {} }) => (
  <div style={{ background: CARD, border: `1px solid ${BORDER}`, borderRadius: 12, padding: 20, ...style }}>{children}</div>
);
const Badge = ({ color, children }) => (
  <span style={{
    background: 'white',
    color,
    border: `1px solid ${color}66`,
    borderRadius: 4,
    padding: "2px 8px",
    fontSize: 11,
    fontWeight: 700
  }}>{children}</span>
);
const SectionTitle = ({ icon, title }) => (
  <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 16 }}>
    <span style={{ fontSize: 18 }}>{icon}</span>
    <span style={{
      fontWeight: 700,
      fontSize: 15,
      background: `linear-gradient(135deg, ${ELECTRIC}, ${CYAN})`,
      WebkitBackgroundClip: "text",
      backgroundClip: "text",
      WebkitTextFillColor: "transparent",
      color: "transparent",
      display: "inline-block"
    }}>{title}</span>
  </div>
);
const Spinner = ({ label = "Loading…" }) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: 40, gap: 12 }}>
    <div style={{ width: 36, height: 36, border: `3px solid ${BORDER}`, borderTop: `3px solid ${ELECTRIC}`, borderRadius: "50%", animation: "spin 0.8s linear infinite" }} />
    <span style={{ color: "#6B7280", fontSize: 12 }}>{label}</span>
  </div>
);

// ── Knowledge Graph ────────────────────────────────────────────
function KnowledgeGraph({ nodes, edges, onNodeClick, activeNode }) {
  if (!nodes.length) return <div style={{ color: "#4B5563", fontSize: 12, padding: 20 }}>No graph data.</div>;
  const W = 620, H = 380;
  const colorFor = (n) => {
    if (n.drifted) return YELLOW;
    switch (n.type) {
      case "doc": return "#B48EFF";
      case "function": return CYAN;
      case "class": return ELECTRIC;
      case "variable": return GREEN;
      case "library": return RED;
      case "test": return "#FFD60A";
      case "commit": return "#00FF9C";
      default: return ELECTRIC;
    }
  };
  const iconFor = (n) => {
    switch (n.type) {
      case "function": return "ƒ";
      case "doc": return "📄";
      case "class": return "⬡";
      case "variable": return "🔹";
      case "library": return "📦";
      case "test": return "🧪";
      case "commit": return "🔗";
      default: return "◈";
    }
  };
  const positioned = nodes.slice(0, 20).map((n, i) => {  // Increased to 20 nodes
    const angle = (2 * Math.PI * i) / Math.min(nodes.length, 20);
    return { ...n, x: W / 2 + (W / 2 - 70) * Math.cos(angle), y: H / 2 + (H / 2 - 60) * Math.sin(angle), r: 22, color: colorFor(n) };
  });
  const getNode = id => positioned.find(n => n.id === id);
  return (
    <svg width="100%" viewBox={`0 0 ${W} ${H}`} style={{ background: "#0D1220", borderRadius: 10 }}>
      <defs><filter id="glow2"><feGaussianBlur stdDeviation="3" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
      {edges.map((e, i) => {
        const a = getNode(e.from), b = getNode(e.to);
        if (!a || !b) return null;
        const strokeColor = e.relation === "calls" ? CYAN : e.relation === "documented_in" ? "#B48EFF" : BORDER;
        return <line key={i} x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={strokeColor} strokeWidth={1.5} strokeDasharray={e.relation === "documented_in" ? "4,3" : "none"}/>;
      })}
      {positioned.map(n => (
        <g key={n.id} onClick={() => onNodeClick(n)} style={{ cursor: "pointer" }}>
          <circle cx={n.x} cy={n.y} r={n.r + 6} fill={n.color + "18"} filter="url(#glow2)"/>
          <circle cx={n.x} cy={n.y} r={n.r} fill={activeNode?.id === n.id ? n.color + "55" : "#111827"} stroke={n.color} strokeWidth={activeNode?.id === n.id ? 3 : 1.5}/>
          <text x={n.x} y={n.y + 4} textAnchor="middle" fill={n.color} fontSize={9} fontFamily="monospace" fontWeight={700}>
            {iconFor(n)}
          </text>
          <text x={n.x} y={n.y + n.r + 14} textAnchor="middle" fill="#aaa" fontSize={8} fontFamily="monospace">
            {(n.id || "").split("/").pop().slice(0, 14)}
          </text>
        </g>
      ))}
    </svg>
  );
}

// ── Drop Zone ──────────────────────────────────────────────────
function DropZone({ label, icon, color, acceptLabel, category, files, onFiles, onRemove }) {
  const [dragging, setDragging] = useState(false);
  const fileRef = useRef();
  const zipRef = useRef();

  const handle = (rawFiles) => onFiles([...rawFiles].map(f => ({ file: f, name: f.name, category, size: f.size })));

  return (
    <div style={{ flex: 1, minWidth: 0 }}>
      <div style={{ fontSize: 12, color, fontWeight: 700, marginBottom: 10, display: "flex", alignItems: "center", gap: 6 }}>
        {icon} {label} {files.length > 0 && <Badge color={color}>{files.length} files</Badge>}
      </div>
      <div
        onDragOver={e => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={e => { e.preventDefault(); setDragging(false); handle(e.dataTransfer.files); }}
        onClick={() => fileRef.current.click()}
        style={{
          border: `2px dashed ${dragging ? color : BORDER}`, borderRadius: 12, padding: "20px 16px",
          textAlign: "center", background: dragging ? color + "11" : "#0A0E1A",
          cursor: "pointer", transition: "all 0.2s", minHeight: 110,
          display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 6
        }}
      >
        <div style={{ fontSize: 24 }}>{icon}</div>
        <div style={{ fontSize: 12, color: "#9CA3AF" }}>Drag & drop or <span style={{ color }}>browse</span></div>
        <div style={{ fontSize: 10, color: "#4B5563" }}>{acceptLabel}</div>
        <button onClick={e => { e.stopPropagation(); zipRef.current.click(); }}
          style={{ marginTop: 4, background: color + "22", color, border: `1px solid ${color}44`, borderRadius: 6, padding: "4px 12px", fontSize: 11, cursor: "pointer", fontWeight: 700 }}>
          Upload ZIP
        </button>
      </div>
      <input ref={fileRef} type="file" multiple style={{ display: "none" }} onChange={e => handle(e.target.files)} />
      <input ref={zipRef} type="file" accept=".zip" style={{ display: "none" }} onChange={e => handle(e.target.files)} />
      {files.length > 0 && (
        <div style={{ marginTop: 8, maxHeight: 100, overflowY: "auto", display: "flex", flexDirection: "column", gap: 4 }}>
          {files.map((f, i) => (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 6, background: CARD, borderRadius: 6, padding: "4px 10px" }}>
              <span style={{ fontSize: 11, fontFamily: "monospace", color: "#CBD5E1", flex: 1, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{f.name}</span>
              <span style={{ fontSize: 10, color: "#4B5563" }}>{(f.size / 1024).toFixed(1)}KB</span>
              <button onClick={() => onRemove(i)} style={{ background: "none", border: "none", color: "#4B5563", cursor: "pointer", fontSize: 13 }}>×</button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

// ── Upload Screen ──────────────────────────────────────────────
function UploadScreen({ onAnalyze, error, loading }) {
  const [codeFiles, setCodeFiles] = useState([]);
  const [docFiles, setDocFiles] = useState([]);

  const addCode = f => setCodeFiles(p => [...p, ...f]);
  const addDoc  = f => setDocFiles(p => [...p, ...f]);

  const total = codeFiles.length + docFiles.length;
  const ready = total > 0 && !loading;

  return (
    <div style={{
      height: "100vh",
      width: "100vw",
      overflow: "hidden",
      background: BG,
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "center",
      padding: "24px 32px",
      fontFamily: "'Segoe UI', sans-serif",
    }}>
      <div style={{ marginBottom: 20, textAlign: "center" }}>
        <img src="/driftis-logo.png" alt="Syncora Logo" style={{ height: 170, marginBottom: 5, width: "auto", display: "block", margin: "0 auto 5px" }} />
        {/* <div style={{
          fontSize: 80,
          fontWeight: 800,
          marginBottom: 4,
          background: `linear-gradient(135deg, ${ELECTRIC}, ${CYAN})`,
          WebkitBackgroundClip: "text",
          backgroundClip: "text",
          WebkitTextFillColor: "transparent",
          color: "transparent",
          display: "inline-block",
        }}>
          Driftis
        </div> */}
        <div style={{ fontSize: 20, color: "#6B7280" }}>
AI-Powered System for Code-Documentation Synchronization and Intelligent Querying        </div>
        <div style={{ fontSize: 12, color: "#6B7280" }}>
          Upload your <span style={{ color: CYAN }}>code repository</span> and <span style={{ color: ELECTRIC }}>documentation files</span> — analysed by your local Groq backend
        </div>
      </div>

      <div style={{ width: "100%", maxWidth: 720 }}>
        <div style={{ display: "flex", gap: 16, marginBottom: 14 }}>
          <DropZone label="Code Repository" icon="📂" color={CYAN} acceptLabel=".py .js .ts .java .go + ZIP"
            category="code" files={codeFiles} onFiles={addCode} onRemove={i => setCodeFiles(f => f.filter((_, j) => j !== i))} />
          <DropZone label="Documentation" icon="📄" color={ELECTRIC} acceptLabel=".md .txt .rst .pdf + ZIP"
            category="doc" files={docFiles} onFiles={addDoc} onRemove={i => setDocFiles(f => f.filter((_, j) => j !== i))} />
        </div>

        <Card style={{ marginBottom: 14, padding: "12px 20px" }}>
          <div style={{ display: "flex", gap: 24, justifyContent: "center" }}>
            {[{ label: "Code files", val: codeFiles.length, color: CYAN }, { label: "Doc files", val: docFiles.length, color: ELECTRIC }, { label: "Total", val: total, color: GREEN }].map((m, i, arr) => (
              <div key={m.label} style={{ display: "flex", alignItems: "center" }}>
                <div style={{ textAlign: "center", paddingRight: i < 2 ? 24 : 0, borderRight: i < 2 ? `1px solid ${BORDER}` : "none" }}>
                  <div style={{ fontSize: 20, fontWeight: 800, color: m.val ? m.color : "#374151" }}>{m.val}</div>
                  <div style={{ fontSize: 11, color: "#6B7280" }}>{m.label}</div>
                </div>
              </div>
            ))}
          </div>
        </Card>

        {/* <Card style={{ marginBottom: 12, padding: "10px 16px", borderLeft: `3px solid ${ELECTRIC}` }}>
          <div style={{ fontSize: 11, color: ELECTRIC, fontWeight: 700, marginBottom: 4 }}>🔌 Backend Connection</div>
          <div style={{ fontSize: 11, color: "#9CA3AF" }}>
            Connecting to <span style={{ fontFamily: "monospace", color: CYAN }}>http://localhost:8000</span> — make sure your FastAPI backend is running:
          </div>
          <div style={{ background: "#0A0E1A", borderRadius: 6, padding: "5px 10px", marginTop: 6, fontFamily: "monospace", fontSize: 11, color: GREEN }}>
            $ python main.py
          </div>
        </Card> */}

        {error && <div style={{ background: RED + "22", color: RED, padding: "8px 16px", borderRadius: 8, fontSize: 12, marginBottom: 12 }}>⚠️ {error}</div>}

        <div style={{ textAlign: "center" }}>
          <button onClick={() => onAnalyze(codeFiles, docFiles)} disabled={!ready}
            style={{
              background: ready ? `linear-gradient(135deg, ${ELECTRIC}, ${CYAN})` : "#1E2A3A",
              border: "none", borderRadius: 12, padding: "12px 56px",
              color: ready ? "#fff" : "#374151", fontSize: 14, fontWeight: 800,
              cursor: ready ? "pointer" : "not-allowed",
              boxShadow: ready ? `0 0 24px ${ELECTRIC}66` : "none", transition: "all 0.3s"
            }}>
            {loading ? "Analyzing…" : "🚀 Analyze Repository"}
          </button>
          <div style={{ fontSize: 11, color: "#4B5563", marginTop: 8 }}>
            {!total ? "Upload at least one file to begin"
              : !docFiles.length ? "Tip: add documentation files for drift detection"
              : !codeFiles.length ? "Tip: add code files for full cross-analysis"
              : "✓ Ready — files will be sent to your FastAPI backend"}
          </div>
        </div>
      </div>
    </div>
  );
}

// ── Analysis Progress Screen ───────────────────────────────────
function AnalysisScreen({ codeCount, docCount }) {
  const steps = [
    { icon: "📂", label: `Sending ${codeCount} code files to backend` },
    { icon: "📄", label: `Processing ${docCount} documentation files` },
    { icon: "🔍", label: "CodeAgent: extracting functions via AST" },
    { icon: "⇄",  label: "SyncAgent: cross-referencing code ↔ docs" },
    { icon: "⚠️", label: "Detecting documentation drift" },
    { icon: "🌐", label: "GraphAgent: building NetworkX knowledge graph" },
    { icon: "🛡️", label: "SafetyAgent: scanning for risky patterns" },
    { icon: "✨", label: "ReviewerAgent: compiling final report" },
  ];
  const [step, setStep] = useState(0);
  useEffect(() => {
    if (step < steps.length - 1) {
      const t = setTimeout(() => setStep(s => s + 1), 1100);
      return () => clearTimeout(t);
    }
  }, [step]);

  return (
    <div style={{
      height: "100vh",
      width: "100vw",
      overflow: "hidden",
      background: BG,
      fontFamily: "'Segoe UI', sans-serif",
      color: "#E2E8F0",
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "center",
      padding: 32,
    }}>
      <div style={{ fontSize: 40, marginBottom: 16 }}>🤖</div>
      <div style={{ fontSize: 18, fontWeight: 800, color: "#fff", marginBottom: 4 }}>Running multi-agent pipeline…</div>
      <div style={{ fontSize: 12, color: "#6B7280", marginBottom: 32 }}>LangGraph · Groq (llama3-70b) · ChromaDB · NetworkX</div>
      <div style={{ width: "100%", maxWidth: 500, display: "flex", flexDirection: "column", gap: 10 }}>
        {steps.map((s, i) => (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 12, opacity: i <= step ? 1 : 0.25, transition: "opacity 0.4s" }}>
            <span style={{ fontSize: 18 }}>{s.icon}</span>
            <span style={{ fontSize: 12, color: i < step ? GREEN : i === step ? CYAN : "#6B7280", fontFamily: "monospace" }}>{s.label}</span>
            {i < step && <span style={{ marginLeft: "auto", color: GREEN }}>✓</span>}
            {i === step && <span style={{ marginLeft: "auto", color: CYAN }}>…</span>}
          </div>
        ))}
      </div>
      <div style={{ marginTop: 32, width: "100%", maxWidth: 500, background: BORDER, borderRadius: 4, height: 4 }}>
        <div style={{ width: `${((step + 1) / steps.length) * 100}%`, height: "100%", background: `linear-gradient(90deg, ${ELECTRIC}, ${CYAN})`, borderRadius: 4, transition: "width 1s ease" }} />
      </div>
    </div>
  );
}

// ── Main Dashboard ─────────────────────────────────────────────
function Dashboard({ data, onReset }) {
  const { result = {}, knowledge_graph = {}, test_stubs = [], audit_log = [] } = data;
  const [tab, setTab] = useState("dashboard");
  const [activeNode, setActiveNode] = useState(null);
  const [drifts, setDrifts] = useState(result.drifts || []);
  const [driftStatus, setDriftStatus] = useState({});
  const [query, setQuery] = useState("");
  const [chat, setChat] = useState([]);
  const [querying, setQuerying] = useState(false);
  const chatEndRef = useRef(null);

  const graphNodes = knowledge_graph.nodes || [];
  const graphEdges = knowledge_graph.edges || [];

  useEffect(() => { chatEndRef.current?.scrollIntoView({ behavior: "smooth" }); }, [chat]);

  const handleDriftAction = async (i, action) => {
    try {
      await apiFetch(`/drift/${i}/${action}`, { method: "POST" });
    } catch {}
    setDriftStatus(s => ({ ...s, [i]: action === "approve" ? "Approved" : "Rejected" }));
  };

  const sendQuery = async () => {
    if (!query.trim() || querying) return;
    const userMsg = query.trim(); setQuery("");
    const newChat = [...chat, { role: "user", content: userMsg }];
    setChat(newChat); setQuerying(true);
    try {
      const resp = await apiFetch("/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: userMsg, history: chat }),
      });
      setChat([...newChat, { role: "assistant", content: resp.answer, sources: resp.sources }]);
    } catch (e) {
      setChat([...newChat, { role: "assistant", content: `⚠️ Backend error: ${e.message}` }]);
    }
    setQuerying(false);
  };

  const TABS = [
    { id: "dashboard", label: "Dashboard",       icon: "⬡" },
    { id: "drift",     label: "Code ↔ Docs",     icon: "⇄" },
    { id: "graph",     label: "Knowledge Graph", icon: "◎" },
    { id: "query",     label: "NL Query",        icon: "✦" },
    { id: "tests",     label: "Tests & Safety",  icon: "⬕" },
    { id: "audit",     label: "Audit Trail",     icon: "☰" },
  ];

  const functions = result.functions || [];
  const safety    = result.safety_issues || [];

  const colorFor = (n) => {
    if (n.drifted) return YELLOW;
    switch (n.type) {
      case "doc": return "#B48EFF";
      case "function": return CYAN;
      case "class": return ELECTRIC;
      case "variable": return GREEN;
      case "library": return RED;
      case "test": return "#FFD60A";
      case "commit": return "#00FF9C";
      default: return ELECTRIC;
    }
  };

  const iconFor = (n) => {
    switch (n.type) {
      case "function": return "ƒ";
      case "doc": return "📄";
      case "class": return "⬡";
      case "variable": return "🔹";
      case "library": return "📦";
      case "test": return "🧪";
      case "commit": return "🔗";
      default: return "◈";
    }
  };

  return (
    <div style={{
      height: "100vh",
      width: "100vw",
      overflow: "hidden",
      background: BG,
      fontFamily: "'Segoe UI', sans-serif",
      color: "#E2E8F0",
      display: "flex",
      flexDirection: "column",
    }}>
      {/* Header */}
      <div style={{ flexShrink: 0, background: "#0D1220", borderBottom: `1px solid ${BORDER}`, padding: "10px 24px", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <img src="/driftis-logo.png" alt="Syncora Logo" style={{ width: 70, height: 70, borderRadius: 8, objectFit: "cover" }} />
          <div>
            <div style={{ fontWeight: 800, fontSize: 15, color: "#fff" }}>AI Doc Command Center</div>
            <div style={{ fontSize: 10, color: "#6B7280", fontFamily: "monospace" }}>
              {result.repo_name || "repo"} · {result.language || "Python"} · {result.total_files || 0} files · <span style={{ color: GREEN }}>Groq llama3-70b</span>
            </div>
          </div>
        </div>
        <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
          <div style={{ width: 8, height: 8, background: GREEN, borderRadius: "50%" }} />
          <span style={{ fontSize: 11, color: GREEN, fontFamily: "monospace" }}>ANALYZED</span>
          <button onClick={onReset} style={{
            background: `linear-gradient(135deg, ${ELECTRIC}44, ${CYAN}22)`,
            color: ELECTRIC,
            border: `1px solid ${ELECTRIC}66`,
            borderRadius: 8,
            padding: "5px 12px",
            fontSize: 11,
            cursor: "pointer",
            fontWeight: 700,
            marginLeft: 8
          }}>↑ New Repo</button>
        </div>
      </div>

      {/* Nav */}
      <div style={{ flexShrink: 0, background: "#0D1220", borderBottom: `1px solid ${BORDER}`, padding: "0 24px", display: "flex", overflow: "hidden" }}>
        {TABS.map(t => (
          <button key={t.id} onClick={() => setTab(t.id)} style={{
            background: tab === t.id ? `linear-gradient(135deg, ${ELECTRIC}22, ${CYAN}11)` : "none",
            border: "none",
            color: tab === t.id ? ELECTRIC : "#6B7280",
            borderBottom: tab === t.id ? `2px solid ${ELECTRIC}` : "2px solid transparent",
            padding: "10px 16px", cursor: "pointer", fontSize: 12, fontWeight: 600,
            display: "flex", alignItems: "center", gap: 6, whiteSpace: "nowrap",
            borderRadius: tab === t.id ? 8 : 0
          }}><span style={{ color: "#fff" }}>{t.icon}</span>{t.label}</button>
        ))}
      </div>

      {/* Scrollable Content */}
      <div style={{ flex: 1, overflowY: "auto", padding: 20 }}>
        <div style={{ maxWidth: 1200, margin: "0 auto" }}>

          {/* ── DASHBOARD ── */}
          {tab === "dashboard" && (
            <div>
              {result.summary && <Card style={{ marginBottom: 14, borderLeft: `3px solid ${ELECTRIC}` }}>
                <div style={{ fontSize: 11, color: ELECTRIC, fontWeight: 700, marginBottom: 6 }}>✦ AI SUMMARY</div>
                <div style={{ fontSize: 13, color: "#CBD5E1", lineHeight: 1.7 }}>{result.summary}</div>
              </Card>}
              {result.doc_vs_code_summary && <Card style={{ marginBottom: 14, borderLeft: `3px solid ${YELLOW}` }}>
                <div style={{ fontSize: 11, color: YELLOW, fontWeight: 700, marginBottom: 6 }}>⇄ CODE vs DOCUMENTATION</div>
                <div style={{ fontSize: 13, color: "#CBD5E1", lineHeight: 1.7 }}>{result.doc_vs_code_summary}</div>
              </Card>}
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(140px,1fr))", gap: 12, marginBottom: 20 }}>
                {[
                  { label: "Doc Coverage",   value: `${result.doc_coverage ?? 0}%`, color: GREEN,    icon: "📄" },
                  { label: "Drift Score",    value: result.drift_score || "—",       color: YELLOW,   icon: "⚠️" },
                  { label: "Drifts Found",   value: drifts.length,                   color: RED,      icon: "🔴" },
                  { label: "Total Files",    value: result.total_files ?? 0,         color: CYAN,     icon: "📁" },
                  { label: "Safety Issues",  value: safety.length,                   color: YELLOW,   icon: "🛡️" },
                  { label: "Test Stubs",     value: test_stubs.length,               color: ELECTRIC, icon: "🧪" },
                ].map(m => (
                  <Card key={m.label} style={{ borderLeft: `3px solid ${m.color}`, padding: 14 }}>
                    <div style={{ fontSize: 18, marginBottom: 4 }}>{m.icon}</div>
                    <div style={{ fontSize: 20, fontWeight: 800, color: m.color }}>{m.value}</div>
                    <div style={{ fontSize: 11, color: "#6B7280", marginTop: 2 }}>{m.label}</div>
                  </Card>
                ))}
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
                <Card>
                  <SectionTitle icon="🤖" title="Agent Activity" />
                  {audit_log.map((l, i) => (
                    <div key={i} style={{ display: "flex", gap: 10, background: "#0A0E1A", borderRadius: 8, padding: "7px 12px", marginBottom: 7, borderLeft: `3px solid ${ELECTRIC}` }}>
                      <span style={{ color: CYAN, fontFamily: "monospace", fontSize: 11, fontWeight: 700, minWidth: 110 }}>[{l.agent}]</span>
                      <span style={{ color: "#CBD5E1", fontSize: 11 }}>{l.action}</span>
                      <Badge color={l.decision === "Done" || l.decision === "Approved" ? GREEN : YELLOW}>{l.decision}</Badge>
                    </div>
                  ))}
                </Card>
                <Card>
                  <SectionTitle icon="📊" title="Module Coverage" />
                  {(result.modules || functions.slice(0, 6).reduce((acc, f) => {
                    const existing = acc.find(m => m.name === f.file);
                    if (!existing) acc.push({ name: f.file?.split("/").pop() || f.file, coverage: f.has_doc ? 90 : 30 });
                    return acc;
                  }, [])).map((m, i) => (
                    <div key={i} style={{ marginBottom: 10 }}>
                      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4 }}>
                        <span style={{ fontSize: 11, fontFamily: "monospace", color: "#CBD5E1" }}>{(m.name || "").split("/").pop()}</span>
                        <span style={{ fontSize: 11, color: CYAN, fontWeight: 700 }}>{m.coverage}%</span>
                      </div>
                      <div style={{ background: "#1E2A3A", borderRadius: 4, height: 6 }}>
                        <div style={{ width: `${m.coverage}%`, height: "100%", background: m.coverage > 70 ? GREEN : m.coverage > 40 ? YELLOW : RED, borderRadius: 4 }} />
                      </div>
                    </div>
                  ))}
                </Card>
              </div>
            </div>
          )}

          {/* ── DRIFT ── */}
          {tab === "drift" && (
            <div>
              <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 16 }}>
                <SectionTitle icon="⇄" title="Documentation Drift" />
                <Badge color={YELLOW}>{drifts.length} drifts detected</Badge>
              </div>
              {drifts.length === 0
                ? <Card><div style={{ color: GREEN }}>✓ No drift detected!</div></Card>
                : drifts.map((d, i) => (
                  <Card key={i} style={{ marginBottom: 12, borderLeft: `3px solid ${YELLOW}` }}>
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 10 }}>
                      <div>
                        <span style={{ color: CYAN, fontFamily: "monospace", fontWeight: 700 }}>{d.function}</span>
                        <span style={{ color: "#4B5563", fontSize: 11, marginLeft: 8 }}>in {d.file}</span>
                        {d.doc_file && <span style={{ color: ELECTRIC, fontSize: 11, marginLeft: 8 }}>↔ {d.doc_file}</span>}
                      </div>
                      {driftStatus[i]
                        ? <Badge color={driftStatus[i] === "Approved" ? GREEN : RED}>{driftStatus[i]}</Badge>
                        : <Badge color={d.severity === "High" ? RED : YELLOW}>{d.severity}</Badge>}
                    </div>
                    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10, marginBottom: 10 }}>
                      <div style={{ background: "#0A0E1A", borderRadius: 8, padding: "10px 12px" }}>
                        <div style={{ fontSize: 10, color: CYAN, fontWeight: 700, marginBottom: 4 }}>◈ CODE</div>
                        <div style={{ fontSize: 11, color: "#CBD5E1" }}>{d.file}</div>
                      </div>
                      <div style={{ background: "#0A0E1A", borderRadius: 8, padding: "10px 12px" }}>
                        <div style={{ fontSize: 10, color: ELECTRIC, fontWeight: 700, marginBottom: 4 }}>📄 DOCS SAY</div>
                        <div style={{ fontSize: 11, color: "#CBD5E1" }}>{d.issue}</div>
                      </div>
                    </div>
                    {!driftStatus[i] && (
                      <div style={{ display: "flex", gap: 8 }}>
                        <button onClick={() => handleDriftAction(i, "approve")} style={{ background: GREEN + "22", color: GREEN, border: `1px solid ${GREEN}44`, borderRadius: 6, padding: "5px 14px", fontSize: 11, cursor: "pointer", fontWeight: 700 }}>✓ Accept Fix</button>
                        <button onClick={() => handleDriftAction(i, "reject")} style={{ background: RED + "22", color: RED, border: `1px solid ${RED}44`, borderRadius: 6, padding: "5px 14px", fontSize: 11, cursor: "pointer", fontWeight: 700 }}>✗ Reject</button>
                      </div>
                    )}
                  </Card>
                ))}
            </div>
          )}

          {/* ── GRAPH ── */}
          {tab === "graph" && (
            <div>
              <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 14 }}>
                <SectionTitle icon="◎" title="Knowledge Graph" />
                <Badge color={CYAN}>{graphNodes.length} nodes</Badge>
                <Badge color={ELECTRIC}>{graphEdges.length} edges</Badge>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr", gap: 14, marginBottom: 14 }}>
                <Card>
                  <div style={{ fontSize: 12, color: ELECTRIC, fontWeight: 700, marginBottom: 12 }}>📊 Graph Properties</div>
                  <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(120px, 1fr))", gap: 12 }}>
                    {[
                      { label: "Functions", value: graphNodes.filter(n => n.type === "function").length, color: CYAN },
                      { label: "Classes", value: graphNodes.filter(n => n.type === "class").length, color: ELECTRIC },
                      { label: "Variables", value: graphNodes.filter(n => n.type === "variable").length, color: GREEN },
                      { label: "Libraries", value: graphNodes.filter(n => n.type === "library").length, color: RED },
                      { label: "Files", value: graphNodes.filter(n => n.type === "file").length, color: "#6C63FF" },
                      { label: "Docs", value: graphNodes.filter(n => n.type === "doc").length, color: "#B48EFF" },
                      { label: "Drifted", value: graphNodes.filter(n => n.drifted).length, color: YELLOW },
                      { label: "Tests", value: graphNodes.filter(n => n.type === "test").length, color: "#FFD60A" },
                    ].map(stat => (
                      <div key={stat.label} style={{ textAlign: "center", padding: 8, background: "#0A0E1A", borderRadius: 8 }}>
                        <div style={{ fontSize: 16, fontWeight: 800, color: stat.color }}>{stat.value}</div>
                        <div style={{ fontSize: 10, color: "#6B7280" }}>{stat.label}</div>
                      </div>
                    ))}
                  </div>
                </Card>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "2fr 1fr", gap: 14 }}>
                <Card style={{ padding: 12 }}>
                  <KnowledgeGraph nodes={graphNodes} edges={graphEdges} onNodeClick={setActiveNode} activeNode={activeNode} />
                  <div style={{ display: "flex", gap: 16, marginTop: 10, justifyContent: "center" }}>
                    {[
                      { color: ELECTRIC, label: "File", icon: "📁" },
                      { color: CYAN, label: "Function", icon: "ƒ" },
                      { color: "#B48EFF", label: "Doc", icon: "📄" },
                      { color: YELLOW, label: "Drifted", icon: "⚠️" },
                      { color: GREEN, label: "Variable", icon: "🔹" },
                      { color: RED, label: "Library", icon: "📦" },
                      { color: "#FFD60A", label: "Test", icon: "🧪" },
                      { color: "#00FF9C", label: "Commit", icon: "🔗" },
                    ].map(l => (
                      <div key={l.label} style={{ display: "flex", alignItems: "center", gap: 4 }}>
                        <span style={{ fontSize: 10 }}>{l.icon}</span>
                        <span style={{ fontSize: 10, color: "#6B7280" }}>{l.label}</span>
                      </div>
                    ))}
                  </div>
                </Card>
                <Card>
                  <div style={{ fontSize: 12, color: ELECTRIC, fontWeight: 700, marginBottom: 12 }}>{activeNode ? `${iconFor(activeNode)} ${activeNode.id}` : "← Click a node"}</div>
                  {activeNode ? (
                    <div style={{ fontSize: 11, lineHeight: 1.9 }}>
                      <div><span style={{ color: "#6B7280" }}>Type: </span><Badge color={colorFor(activeNode)}>{activeNode.type}</Badge></div>
                      {activeNode.file && <div style={{ marginTop: 8 }}><span style={{ color: "#6B7280" }}>File: </span><span style={{ fontFamily: "monospace", fontSize: 10 }}>{activeNode.file.split('/').pop()}</span></div>}
                      {activeNode.has_doc !== undefined && <div style={{ marginTop: 8 }}><span style={{ color: "#6B7280" }}>Docs: </span><Badge color={activeNode.has_doc ? GREEN : RED}>{activeNode.has_doc ? "Yes" : "No"}</Badge></div>}
                      {activeNode.drifted && <div style={{ marginTop: 8 }}><Badge color={YELLOW}>⚠️ Documentation Drift</Badge></div>}
                      {activeNode.params && activeNode.params.length > 0 && <div style={{ marginTop: 8 }}><span style={{ color: "#6B7280" }}>Params: </span><span style={{ fontFamily: "monospace", fontSize: 10 }}>{activeNode.params.join(', ')}</span></div>}
                      <div style={{ marginTop: 12, background: "#0A0E1A", borderRadius: 6, padding: 10, fontSize: 10 }}>
                        <div style={{ color: "#6B7280", marginBottom: 4 }}>Connections: {graphEdges.filter(e => e.from === activeNode.id || e.to === activeNode.id).length}</div>
                        <div style={{ color: "#6B7280" }}>Depends on: {graphEdges.filter(e => e.to === activeNode.id).length}</div>
                        <div style={{ color: "#6B7280" }}>Affects: {graphEdges.filter(e => e.from === activeNode.id).length}</div>
                      </div>
                    </div>
                  ) : <div style={{ color: "#4B5563", fontSize: 11 }}>Select a node to see details and impact analysis.</div>}
                </Card>
              </div>
            </div>
          )}

          {/* ── NL QUERY ── */}
          {tab === "query" && (
            <div>
              <SectionTitle icon="✦" title="Natural Language Query" />
              <Card style={{ marginBottom: 14 }}>
                <div style={{ fontSize: 11, color: "#4B5563", marginBottom: 8 }}>Suggested:</div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                  {["What functions are undocumented?", "Where does the doc contradict the code?", "What are the biggest risks?", "Which files have the most drift?"].map(s => (
                    <button key={s} onClick={() => setQuery(s)} style={{
                      background: `linear-gradient(135deg, ${ELECTRIC}33, ${CYAN}11)`,
                      color: ELECTRIC,
                      border: `1px solid ${ELECTRIC}55`,
                      borderRadius: 20,
                      padding: "5px 12px",
                      fontSize: 11,
                      cursor: "pointer"
                    }}>{s}</button>
                  ))}
                </div>
              </Card>
              <Card style={{ display: "flex", flexDirection: "column", height: "calc(100vh - 320px)" }}>
                <div style={{ flex: 1, overflowY: "auto", marginBottom: 14 }}>
                  {chat.length === 0 && <div style={{ color: "#374151", fontSize: 12, textAlign: "center", marginTop: 40 }}>Ask anything — answers come from your backend via ChromaDB RAG + Groq</div>}
                  {chat.map((m, i) => (
                    <div key={i} style={{ marginBottom: 14, display: "flex", gap: 10 }}>
                      <div style={{ minWidth: 28, height: 28, borderRadius: "50%", background: m.role === "user" ? ELECTRIC + "33" : CYAN + "22", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 12 }}>
                        {m.role === "user" ? "👤" : "🤖"}
                      </div>
                      <div style={{ background: m.role === "user" ? "#1E2A3A" : "#0A0E1A", borderRadius: 10, padding: "10px 14px", fontSize: 12, color: "#CBD5E1", lineHeight: 1.7, flex: 1, borderLeft: `3px solid ${m.role === "user" ? ELECTRIC : CYAN}` }}>
                        <pre style={{ margin: 0, fontFamily: "inherit", whiteSpace: "pre-wrap" }}>{m.content}</pre>
                        {m.sources?.length > 0 && <div style={{ marginTop: 6, fontSize: 10, color: "#4B5563" }}>Sources: {m.sources.join(", ")}</div>}
                      </div>
                    </div>
                  ))}
                  {querying && <div style={{ color: CYAN, fontSize: 12, fontFamily: "monospace", padding: "0 38px" }}>Querying Groq via RAG…</div>}
                  <div ref={chatEndRef} />
                </div>
                <div style={{ display: "flex", gap: 10, flexShrink: 0 }}>
                  <input value={query} onChange={e => setQuery(e.target.value)} onKeyDown={e => e.key === "Enter" && sendQuery()}
                    placeholder="Ask about your codebase…"
                    style={{ flex: 1, background: "#0A0E1A", border: `1px solid ${BORDER}`, borderRadius: 8, padding: "10px 14px", color: "#fff", fontSize: 12, outline: "none", fontFamily: "monospace" }} />
                  <button onClick={sendQuery} disabled={querying} style={{ background: `linear-gradient(135deg, ${ELECTRIC}, ${CYAN})`, border: "none", borderRadius: 8, padding: "10px 20px", color: "#fff", fontSize: 12, fontWeight: 700, cursor: "pointer" }}>
                    {querying ? "…" : "Ask ✦"}
                  </button>
                </div>
              </Card>
            </div>
          )}

          {/* ── TESTS & SAFETY ── */}
          {tab === "tests" && (
            <div>
              <SectionTitle icon="⬕" title="Tests & Safety Center" />
              <div style={{ display: "grid", gridTemplateColumns: "repeat(4,1fr)", gap: 14, marginBottom: 14 }}>
                {[
                  { label: "Functions",     value: functions.length,                           color: CYAN,    icon: "ƒ"  },
                  { label: "Documented",    value: functions.filter(f => f.has_doc).length,    color: GREEN,   icon: "✅" },
                  { label: "Undocumented",  value: functions.filter(f => !f.has_doc).length,   color: RED,     icon: "❌" },
                  { label: "Safety Issues", value: safety.length,                              color: YELLOW,  icon: "🛡️" },
                ].map(m => (
                  <Card key={m.label} style={{ display: "flex", alignItems: "center", gap: 14 }}>
                    <div style={{ fontSize: 26 }}>{m.icon}</div>
                    <div><div style={{ fontSize: 22, fontWeight: 800, color: m.color }}>{m.value}</div>
                    <div style={{ fontSize: 11, color: "#6B7280" }}>{m.label}</div></div>
                  </Card>
                ))}
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 14 }}>
                <Card>
                  <SectionTitle icon="🧪" title="Generated Test Stubs" />
                  {test_stubs.length === 0
                    ? <div style={{ color: "#4B5563", fontSize: 12 }}>No test stubs generated.</div>
                    : test_stubs.map((stub, i) => (
                      <pre key={i} style={{ background: "#0A0E1A", borderRadius: 8, padding: 12, fontSize: 11, color: "#CBD5E1", fontFamily: "monospace", marginBottom: 10, overflow: "auto" }}>{stub}</pre>
                    ))}
                </Card>
                <Card>
                  <SectionTitle icon="ƒ" title="Function Inventory" />
                  <div style={{ maxHeight: 280, overflowY: "auto" }}>
                    {functions.map((f, i) => (
                      <div key={i} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "7px 10px", background: "#0A0E1A", borderRadius: 6, marginBottom: 6 }}>
                        <div>
                          <span style={{ fontFamily: "monospace", fontSize: 11, color: "#CBD5E1" }}>{f.name}</span>
                          <span style={{ fontSize: 10, color: "#4B5563", marginLeft: 6 }}>{(f.file || "").split("/").pop()}</span>
                        </div>
                        <div style={{ display: "flex", gap: 4 }}>
                          <Badge color={f.has_doc ? GREEN : RED}>{f.has_doc ? "Docs ✓" : "No Docs"}</Badge>
                          {f.drifted && <Badge color={YELLOW}>Drift</Badge>}
                        </div>
                      </div>
                    ))}
                  </div>
                  {safety.length > 0 && <>
                    <div style={{ fontSize: 12, color: YELLOW, fontWeight: 700, marginTop: 16, marginBottom: 10 }}>🛡️ Safety Issues</div>
                    {safety.map((s, i) => (
                      <div key={i} style={{ background: "#0A0E1A", borderRadius: 8, padding: "10px 12px", marginBottom: 8, borderLeft: `3px solid ${RED}` }}>
                        <div style={{ fontFamily: "monospace", fontSize: 11, color: RED, marginBottom: 4 }}>🚫 {s.name}</div>
                        <div style={{ fontSize: 10, color: "#6B7280" }}>{s.reason} · <Badge color={s.severity === "HIGH" ? RED : YELLOW}>{s.severity}</Badge></div>
                      </div>
                    ))}
                  </>}
                </Card>
              </div>
            </div>
          )}

          {/* ── AUDIT ── */}
          {tab === "audit" && (
            <div>
              <SectionTitle icon="☰" title="Audit Trail & Decision Logs" />
              <Card>
                <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12 }}>
                  <thead>
                    <tr style={{ borderBottom: `1px solid ${BORDER}` }}>
                      {["Agent", "Action", "Decision", "Type"].map(h => (
                        <th key={h} style={{ padding: "8px 12px", textAlign: "left", color: "#6B7280", fontWeight: 600, fontSize: 11 }}>{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {audit_log.map((r, i) => (
                      <tr key={i} style={{ borderBottom: `1px solid ${BORDER}22` }}
                        onMouseEnter={e => e.currentTarget.style.background = "#1E2A3A"}
                        onMouseLeave={e => e.currentTarget.style.background = "transparent"}>
                        <td style={{ padding: "10px 12px" }}><Badge color={ELECTRIC}>{r.agent}</Badge></td>
                        <td style={{ padding: "10px 12px", color: "#CBD5E1", fontSize: 11 }}>{r.action}</td>
                        <td style={{ padding: "10px 12px" }}><Badge color={r.decision === "Done" || r.decision === "Approved" ? GREEN : r.decision === "Blocked" ? RED : YELLOW}>{r.decision}</Badge></td>
                        <td style={{ padding: "10px 12px" }}><Badge color={CYAN}>Auto</Badge></td>
                      </tr>
                    ))}
                    {drifts.map((d, i) => (
                      <tr key={`d${i}`} style={{ borderBottom: `1px solid ${BORDER}22` }}
                        onMouseEnter={e => e.currentTarget.style.background = "#1E2A3A"}
                        onMouseLeave={e => e.currentTarget.style.background = "transparent"}>
                        <td style={{ padding: "10px 12px" }}><Badge color={YELLOW}>DocSyncAgent</Badge></td>
                        <td style={{ padding: "10px 12px", color: "#CBD5E1", fontSize: 11 }}>Drift: {d.function}() ↔ {d.doc_file || "docs"}</td>
                        <td style={{ padding: "10px 12px" }}><Badge color={driftStatus[i] === "Approved" ? GREEN : driftStatus[i] === "Rejected" ? RED : YELLOW}>{driftStatus[i] || "Pending"}</Badge></td>
                        <td style={{ padding: "10px 12px" }}><Badge color={ELECTRIC}>Human Review</Badge></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </Card>
            </div>
          )}

        </div>
      </div>
    </div>
  );
}

// ── Root ───────────────────────────────────────────────────────
export default function App() {
  const [stage, setStage] = useState("upload");
  const [analysisData, setAnalysisData] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [counts, setCounts] = useState({ code: 0, doc: 0 });

  const handleAnalyze = async (codeFiles, docFiles) => {
    setLoading(true); setError(null);
    setCounts({ code: codeFiles.length, doc: docFiles.length });
    setStage("analyzing");
    try {
      const filesToUpload = [...codeFiles, ...docFiles].map(f => f.file);
      const data = await uploadFiles(filesToUpload);
      setAnalysisData(data);
      setStage("dashboard");
    } catch (e) {
      setError(`Backend error: ${e.message}. Is your FastAPI server running? Run: python main.py`);
      setStage("upload");
    }
    setLoading(false);
  };

  const reset = () => { setStage("upload"); setAnalysisData(null); setError(null); };

  return (
    <>
      <GlobalStyle />
      {stage === "upload"    && <UploadScreen onAnalyze={handleAnalyze} error={error} loading={loading} />}
      {stage === "analyzing" && <AnalysisScreen codeCount={counts.code} docCount={counts.doc} />}
      {stage === "dashboard" && <Dashboard data={analysisData} onReset={reset} />}
    </>
  );
}