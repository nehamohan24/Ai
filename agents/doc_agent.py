import os
from ingestion.pdf_reader import load_doc_files

class DocAgent:
    DOC_EXTS = {".md", ".txt", ".rst", ".adoc", ".pdf"}

    def run(self, repo_path: str) -> dict:
        doc_paths = []
        for root, _, files in os.walk(repo_path):
            if any(s in root for s in [".git", "__pycache__", "venv"]):
                continue
            for f in files:
                if any(f.endswith(ext) for ext in self.DOC_EXTS):
                    doc_paths.append(os.path.join(root, f))
        docs = load_doc_files(doc_paths)
        print(f"[DocAgent] Loaded {len(docs)} documentation files")
        return docs
