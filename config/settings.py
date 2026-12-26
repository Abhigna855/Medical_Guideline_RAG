import os
from pathlib import Path

# Root directory of the project
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Data directories
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
EVALUATION_DATA_DIR = PROJECT_ROOT / "data" / "evaluation"

# Vector database directory
VECTOR_DB_DIR = PROJECT_ROOT / "vector_db"

# Ollama configuration
OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    # Ollama on Windows commonly listens on IPv4 only. Using localhost can
    # resolve to ::1 first and fail even while the IPv4 listener is healthy.
    "http://127.0.0.1:11434"
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "nomic-embed-text"
)

# ChromaDB configuration
CHROMA_COLLECTION = "nice_ng28_guidelines"

# Text chunking configuration
CHUNK_SIZE = 900
CHUNK_OVERLAP = 150

# Guideline information
GUIDELINE_TITLE = "Type 2 diabetes in adults: management"
GUIDELINE_CODE = "NICE NG28"
GUIDELINE_VERSION = "Last updated 18 February 2026"
