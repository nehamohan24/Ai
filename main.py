import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import analyze, query, drift, graph, audit, debug

app = FastAPI(title="AI Doc Command Center", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.include_router(analyze.router, prefix="/api")
app.include_router(query.router,   prefix="/api")
app.include_router(drift.router,   prefix="/api")
app.include_router(graph.router,   prefix="/api")
app.include_router(audit.router,   prefix="/api")
app.include_router(debug.router,   prefix="/api")

@app.get("/")
def root():
    return {"status": "AI Doc Command Center running"}

if __name__ == "__main__":
    # When binding on Windows, uvicorn occasionally tries to open
    # two sockets (IPv4 and IPv6) which leads to a spurious
    # "only one usage of each socket address" error. Using localhost
    # and passing the app object directly avoids the double-bind.
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=False)

