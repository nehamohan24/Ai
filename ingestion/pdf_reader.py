import pdfplumber
from pathlib import Path


def extract_pdf_text(filepath: str) -> str:
    """Extract all text from a PDF file using pdfplumber."""
    text_parts = []
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
    except Exception as e:
        return f"[PDF extraction error: {e}]"
    return "\n\n".join(text_parts)


def load_doc_files(doc_paths: list[str]) -> dict[str, str]:
    """Load all doc files (.md, .txt, .rst, .pdf) → {filename: content}."""
    docs = {}
    for path in doc_paths:
        p = Path(path)
        try:
            if p.suffix.lower() == ".pdf":
                docs[path] = extract_pdf_text(path)
            else:
                docs[path] = p.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            docs[path] = f"[Read error: {e}]"
    return docs