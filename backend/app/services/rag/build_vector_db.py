"""Builds the FAISS vector index from the project CSVs.

Run this once (and again any time the CSVs change):

    python -m rag.build_vector_db

It reads documents/*.csv, embeds every chunk with a local sentence-transformers
model, and writes a FAISS index to vector_store/faiss_index/.
"""
from __future__ import annotations

import logging
import sys
import time

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

from .config import EMBEDDING_MODEL_NAME, FAISS_INDEX_DIR, LOG_LEVEL
from .document_loader import load_all_documents

logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def build_and_save_index() -> None:
    """Load all source documents, embed them, and persist a FAISS index."""
    documents = load_all_documents()
    if not documents:
        logger.error("No documents to index. Aborting — check documents/ directory.")
        sys.exit(1)

    logger.info("Loading embedding model '%s' (first run downloads it, may take a while)...", EMBEDDING_MODEL_NAME)
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)

    logger.info("Embedding %d chunks and building FAISS index...", len(documents))
    start = time.time()
    vector_store = FAISS.from_documents(documents, embeddings)
    elapsed = time.time() - start
    logger.info("Index built in %.1fs.", elapsed)

    FAISS_INDEX_DIR.mkdir(parents=True, exist_ok=True)
    vector_store.save_local(str(FAISS_INDEX_DIR))
    logger.info("Saved FAISS index to %s", FAISS_INDEX_DIR)


if __name__ == "__main__":
    build_and_save_index()
