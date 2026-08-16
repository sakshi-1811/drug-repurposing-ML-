"""Configuration constants for the DrugRepurpose RAG pipeline.

Keeping these in one place means build_vector_db.py and retriever.py can
never drift out of sync on index paths, model names, or chunk sizes.
"""
from __future__ import annotations

import os
from pathlib import Path

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent.parent / "data"
DOCUMENTS_DIR: Path = PROJECT_ROOT / "documents"
VECTOR_STORE_DIR: Path = PROJECT_ROOT / "vector_store"
FAISS_INDEX_DIR: Path = VECTOR_STORE_DIR / "faiss_index"

DRUG_PROFILES_CSV: Path = DOCUMENTS_DIR / "drug_profiles.csv"
REPURPOSING_DATASET_CSV: Path = DOCUMENTS_DIR / "drug_repurposing_dataset_v2.csv"

# --------------------------------------------------------------------------
# Embeddings
# --------------------------------------------------------------------------
EMBEDDING_MODEL_NAME: str = "sentence-transformers/all-MiniLM-L6-v2"

# --------------------------------------------------------------------------
# Chunking (documents here are short structured records, so chunking is
# mostly a safety net for any unusually long free-text fields)
# --------------------------------------------------------------------------
CHUNK_SIZE: int = 800
CHUNK_OVERLAP: int = 100

# --------------------------------------------------------------------------
# Retrieval
# --------------------------------------------------------------------------
TOP_K: int = 5
SCORE_THRESHOLD: float = 0.35  # below this similarity, treat as "no match"

# --------------------------------------------------------------------------
# LLM (Gemini via LangChain)
# --------------------------------------------------------------------------
LLM_MODEL_NAME: str = "gemini-2.5-flash"
LLM_TEMPERATURE: float = 0.2
GOOGLE_API_KEY: str | None = os.environ.get("GOOGLE_API_KEY")

# --------------------------------------------------------------------------
# Misc
# --------------------------------------------------------------------------
LOG_LEVEL: str = os.environ.get("DRUGREPURPOSE_LOG_LEVEL", "INFO")
NO_CONTEXT_MESSAGE: str = "I couldn't find reliable information in the knowledge base."
