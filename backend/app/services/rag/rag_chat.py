"""Ties retrieval + prompt + Gemini LLM together into a single chat interface.

`RagChat.answer()` is the one method the rest of the app needs to call. It:
  1. retrieves top-K relevant chunks (with a metadata filter if one is detected),
  2. formats them + recent chat history into the medical system prompt,
  3. calls Gemini 2.5 Flash to generate a grounded answer,
  4. appends a Sources section derived directly from retrieved metadata
     (not left to the LLM to hallucinate).
"""
from __future__ import annotations

import logging
import re
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from .config import GOOGLE_API_KEY, LLM_MODEL_NAME, LLM_TEMPERATURE, NO_CONTEXT_MESSAGE, TOP_K
from .prompts import SYSTEM_PROMPT, format_chat_history, format_context
from .retriever import RetrievedChunk, VectorIndexUnavailableError, index_is_ready, retrieve

logger = logging.getLogger(__name__)


class RagChatConfigError(RuntimeError):
    """Raised when the RAG chat can't run (missing index or API key)."""


def _detect_metadata_filter(query: str) -> dict[str, Any] | None:
    """Very small heuristic hybrid-retrieval helper: if the question names a
    known drug class keyword, narrow the search with a metadata filter on
    top of semantic similarity. Best-effort only — falls back to pure
    semantic search if nothing matches."""
    class_keywords = {
        "statin": "Statin",
        "egfr": "EGFR Inhibitor",
        "tnf": "TNF-alpha Inhibitor",
        "xanthine oxidase": "Xanthine Oxidase Inhibitor",
    }
    lowered = query.lower()
    for keyword, drug_class in class_keywords.items():
        if keyword in lowered:
            return {"drug_class": drug_class}
    return None


def _build_sources_section(chunks: list[RetrievedChunk]) -> str:
    if not chunks:
        return ""
    seen: set[tuple[str, str]] = set()
    lines = []
    for chunk in chunks:
        meta = chunk.metadata
        key = (meta.get("drug_name", "unknown"), meta.get("source", "unknown"))
        if key in seen:
            continue
        seen.add(key)
        label = meta.get("drug_name", "unknown")
        if meta.get("disease_name"):
            label += f" ({meta['disease_name']})"
        lines.append(f"- {label} — {meta.get('source', 'unknown')}, similarity {chunk.similarity_score}")
    return "\n\n**Sources:**\n" + "\n".join(lines)


class RagChat:
    """Stateless-per-call RAG chat engine. Conversation memory is passed in
    by the caller (e.g. Streamlit session state) rather than held internally,
    so it behaves correctly across Streamlit reruns and multiple sessions."""

    def __init__(self) -> None:
        if not GOOGLE_API_KEY:
            raise RagChatConfigError(
                "GOOGLE_API_KEY is not set. Export it before running Streamlit, e.g.\n"
                "  export GOOGLE_API_KEY=your-key-here"
            )
        if not index_is_ready():
            raise RagChatConfigError(
                "FAISS index not found. Run `python -m rag.build_vector_db` first."
            )
        self._llm = ChatGoogleGenerativeAI(
            model=LLM_MODEL_NAME,
            temperature=LLM_TEMPERATURE,
            google_api_key=GOOGLE_API_KEY,
        )

    def answer(self, query: str, history: list[dict[str, str]] | None = None) -> str:
        """Answer a doctor's question, grounded in retrieved context.

        Args:
            query: the current question.
            history: prior turns as [{"role": "user"/"assistant", "content": str}, ...]
        """
        history = history or []
        query = query.strip()
        if not query:
            return "Go ahead, ask me about a drug, a disease, or repurposing evidence."

        metadata_filter = _detect_metadata_filter(query)
        try:
            chunks = retrieve(query, top_k=TOP_K, metadata_filter=metadata_filter)
        except VectorIndexUnavailableError as exc:
            raise RagChatConfigError(str(exc)) from exc

        if not chunks:
            return NO_CONTEXT_MESSAGE

        prompt_text = SYSTEM_PROMPT.format(
            chat_history=format_chat_history(history),
            context=format_context(chunks),
            question=query,
        )

        try:
            response = self._llm.invoke([SystemMessage(content=prompt_text), HumanMessage(content=query)])
            answer_text = response.content if hasattr(response, "content") else str(response)
        except Exception:
            logger.exception("Gemini call failed.")
            raise

        answer_text = answer_text.strip()

        # Don't bolt a Sources section onto the canonical "no info" message.
        if answer_text != NO_CONTEXT_MESSAGE and not re.search(r"\*\*Sources:?\*\*", answer_text, re.I):
            answer_text += _build_sources_section(chunks)

        return answer_text


_rag_chat_singleton: RagChat | None = None


def get_rag_chat() -> RagChat:
    """Lazily construct (and cache) the RagChat instance for this process."""
    global _rag_chat_singleton
    if _rag_chat_singleton is None:
        _rag_chat_singleton = RagChat()
    return _rag_chat_singleton
