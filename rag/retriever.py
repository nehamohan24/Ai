from rag.vector_store import query_similar

RAG_SYSTEM = """You are an AI assistant for a code documentation system.
Answer questions about the codebase using the provided context.
Be concise and mention specific files and functions. Use bullet points."""

def answer_query(question: str, history: list[dict] = None) -> dict:
    """RAG query: retrieve relevant chunks then answer with Groq."""
    chunks = query_similar(question, n=5)
    context = "\n\n".join(f"[{c['source']}]\n{c['content']}" for c in chunks)
    sources = list({c["source"] for c in chunks})

    try:
        from core.groq_client import chat
        
        # Build a single prompt with everything embedded (no message list complexity)
        full_prompt = f"""{RAG_SYSTEM}

Context from codebase:
{context}

Question: {question}"""
        
        # Pass as a single user message only, no history
        answer = chat([{"role": "user", "content": full_prompt}])
        return {"answer": answer, "sources": sources}
    except Exception as e:
        return {
            "answer": f"Unable to generate answer due to API unavailability: {str(e)[:100]}...",
            "sources": sources
        }