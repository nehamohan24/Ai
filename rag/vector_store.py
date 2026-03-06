import chromadb
from chromadb.utils import embedding_functions
from core.config import CHROMA_PATH

_client = None
_collection = None

def get_collection():
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(path=CHROMA_PATH)
        ef = embedding_functions.DefaultEmbeddingFunction()
        _collection = _client.get_or_create_collection("repo_docs", embedding_function=ef)
    return _collection

def index_documents(docs: dict[str, str]):
    """Index code + doc files into ChromaDB."""
    col = get_collection()
    ids, texts, metas = [], [], []
    for i, (path, content) in enumerate(docs.items()):
        chunks = [content[j:j+800] for j in range(0, min(len(content), 4000), 800)]
        for k, chunk in enumerate(chunks):
            ids.append(f"{i}_{k}")
            texts.append(chunk)
            metas.append({"source": path})
    if ids:
        col.upsert(ids=ids, documents=texts, metadatas=metas)
    print(f"[VectorStore] Indexed {len(ids)} chunks from {len(docs)} files")

def query_similar(query: str, n: int = 5) -> list[dict]:
    col = get_collection()
    results = col.query(query_texts=[query], n_results=n)
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    return [{"content": d, "source": m.get("source", "")} for d, m in zip(docs, metas)]