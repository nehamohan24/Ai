from rag.vector_store import query_similar
from core.groq_client import chat

RAG_SYSTEM = """You are an AI assistant for a code documentation system.
Answer questions about the codebase using the provided context.
Be concise and mention specific files and functions. Use bullet points."""

def answer_query(question: str, history: list[dict] = None) -> dict:
    """RAG query: retrieve relevant chunks then answer with Groq."""
    chunks = query_similar(question, n=5)
    context = "\n\n".join(f"[{c['source']}]\n{c['content']}" for c in chunks)
    sources = list({c["source"] for c in chunks})

    messages = history or []
    messages = messages + [{
        "role": "user",
        "content": f"Context:\n{context}\n\nQuestion: {question}"
    }]

    answer = chat(messages, system=RAG_SYSTEM)
    return {"answer": answer, "sources": sources}