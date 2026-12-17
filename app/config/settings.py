"""Common settings (all tasks). Values can be overridden in .env"""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parents[2]
load_dotenv(BASE / ".env")

DOCS_DIR = BASE / "data" / "docs"
INDEX_DIR = BASE / "data" / "index"
OUTPUT_DIR = BASE / "outputs"

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
CHAT_MODEL = os.getenv("CHAT_MODEL", "llama3.2:3b")
EMBED_MODEL = os.getenv("EMBED_MODEL", "all-minilm")
RERANK_MODEL = os.getenv("RERANK_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")

PG_ADMIN_DSN = os.getenv("PG_ADMIN_DSN", "postgresql://postgres:postgres@localhost:5434/company")
PG_READONLY_DSN = os.getenv("PG_READONLY_DSN", "postgresql://rag_reader:reader_pass@localhost:5434/company")

QUEUE_BACKEND = os.getenv("QUEUE_BACKEND", "simple")          # simple | celery
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6380/0")
TESSERACT_CMD = os.getenv("TESSERACT_CMD", r"C:\Program Files\Tesseract-OCR\tesseract.exe")

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# Access control: file name (or "file:sheet") -> roles. Unknown files default to HR only.
ACCESS_RULES = {
    "leave_policy.pdf": ["employee", "hr"],
    "employee_handbook.docx": ["employee", "hr"],
    "salary_revision_policy.pdf": ["hr"],
    "leave_data.xlsx": ["hr"],
    "leave_data.xlsx:Holidays": ["employee", "hr"],
}
DEFAULT_ROLES = ["hr"]
