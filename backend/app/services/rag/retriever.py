"""Lazy-loading retriever over the persisted FAISS index.

Loading a FAISS index + embedding model is not free, so this module loads
them once per process (module-level cache) instead of on every question.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

from .config import EMBEDDING_MODEL_NAME, FAISS_INDEX_DIR, SCORE_THRESHOLD, TOP_K

logger = logging.getLogger(__name__)

class VectorIndexUnavailableError(RuntimeError):
    """Raised when the FAISS index hasn't been built yet (or fails to load)."""


class _Cache:
    embeddings: HuggingFaceEmbeddings | None = None
    vector_store: FAISS | None = None


_cache = _Cache()


def _get_embeddings() -> HuggingFaceEmbeddings:
    if _cache.embeddings is None:
        logger.info("Loading embedding model '%s'...", EMBEDDING_MODEL_NAME)
        _cache.embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
    return _cache.embeddings


def _get_vector_store() -> FAISS:
    if _cache.vector_store is not None:
        return _cache.vector_store

    if not FAISS_INDEX_DIR.exists():
        raise VectorIndexUnavailableError(
            f"No FAISS index found at {FAISS_INDEX_DIR}. "
            "Run `python -m rag.build_vector_db` first."
        )

    try:
        embeddings = _get_embeddings()
        _cache.vector_store = FAISS.load_local(
            str(FAISS_INDEX_DIR),
            embeddings,
            allow_dangerous_deserialization=True,  # index is built locally by us, not untrusted
        )
    except Exception as exc:  # noqa: BLE001 - surfaced as a typed error for callers
        raise VectorIndexUnavailableError(f"Failed to load FAISS index: {exc}") from exc

    return _cache.vector_store


@dataclass
class RetrievedChunk:
    """A single retrieved document plus its similarity score."""

    document: Document
    similarity_score: float  # 0..1, higher = more similar
    metadata: dict[str, Any] = field(init=False)

    def __post_init__(self) -> None:
        self.metadata = self.document.metadata


def retrieve(
    query: str,
    top_k: int = TOP_K,
    metadata_filter: dict[str, Any] | None = None,
) -> list[RetrievedChunk]:
    """Run similarity search over the FAISS index.

    Args:
        query: the natural-language question.
        top_k: number of chunks to return.
        metadata_filter: optional exact-match filter, e.g. {"drug_class": "Statin"}.
            Applied as a LangChain FAISS metadata filter (simple hybrid retrieval:
            semantic similarity narrowed by a structured field).

    Returns:
        Retrieved chunks sorted by descending similarity, already filtered by
        SCORE_THRESHOLD. Empty list if the index is unavailable or nothing
        clears the threshold.
    """
    try:
        vector_store = _get_vector_store()
    except VectorIndexUnavailableError:
        logger.exception("Vector index unavailable during retrieval.")
        raise

    # FAISS returns L2 distance by default via similarity_search_with_score;
    # convert to a bounded 0..1 "similarity-ish" score for a friendlier UI.
    raw_results = vector_store.similarity_search_with_score(
        query, k=top_k, filter=metadata_filter
    )

    chunks: list[RetrievedChunk] = []
    for doc, distance in raw_results:
        similarity = 1.0 / (1.0 + float(distance))
        if similarity < SCORE_THRESHOLD:
            continue
        chunks.append(RetrievedChunk(document=doc, similarity_score=round(similarity, 3)))

    chunks.sort(key=lambda c: c.similarity_score, reverse=True)
    return chunks


def index_is_ready() -> bool:
    """Cheap check the UI can use to decide whether to attempt RAG at all."""
    return FAISS_INDEX_DIR.exists() and any(FAISS_INDEX_DIR.iterdir())
