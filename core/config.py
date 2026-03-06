from dotenv import load_dotenv
import os

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL   = os.getenv("GROQ_MODEL", "llama3-70b-8192")
CHROMA_PATH  = os.getenv("CHROMA_DB_PATH", "./storage/chroma_db")
AUDIT_PATH   = os.getenv("AUDIT_LOG_PATH", "./storage/audit_log.json")
REPO_PATH    = os.getenv("REPO_PATH", "./watched_repo")