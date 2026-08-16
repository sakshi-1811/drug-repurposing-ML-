"""Doctor-friendly chatbot: answers questions about diseases/drugs.

Primary path: retrieval-augmented generation (rag/rag_chat.py) over the
project's CSV knowledge base, using Gemini 2.5 Flash.

Fallback path: if the FAISS index hasn't been built yet, or GOOGLE_API_KEY
isn't set, or the Gemini call fails for any reason, this module falls back
to the original curated-dictionary lookup so the Doctor Chat page never
just breaks.
"""
import logging

from .curated_treatments import CURATED_TREATMENTS

logger = logging.getLogger(__name__)


def _find_disease_key(text: str):
    text = text.lower()
    for key in CURATED_TREATMENTS:
        if key in text:
            return key
    # loose token match
    words = set(text.replace(",", " ").replace("?", " ").split())
    best, best_score = None, 0
    for key in CURATED_TREATMENTS:
        score = len(set(key.split()) & words)
        if score > best_score:
            best, best_score = key, score
    return best if best_score > 0 else None


def _find_drug(text: str):
    """Search every curated drug entry for a name match. Returns (disease_key, drug_dict) or None."""
    text = text.lower()
    for disease_key, drugs in CURATED_TREATMENTS.items():
        for drug in drugs:
            base_name = drug["name"].split("(")[0].strip().lower()
            if base_name and base_name in text:
                return disease_key, drug
    return None


def _explain_drug_simple(drug: dict, disease_key: str = None) -> str:
    where = f" for **{disease_key.title()}**" if disease_key else ""
    return (
        f"**{drug['name']}** ({drug['drug_class']}) — *{drug['line']}*{where}\n\n"
        f"🩺 **In plain terms:** {drug['typical_role']}.\n\n"
        f"⚠️ **Watch for:** {drug['common_side_effects']}.\n\n"
        f"💬 Think of it as: a {drug['drug_class'].lower()} you'd typically reach for "
        f"{'first' if 'first' in drug['line'].lower() else 'after first-line options'} "
        f"when treating this condition."
    )


def _explain_disease_simple(disease_key: str) -> str:
    drugs = CURATED_TREATMENTS[disease_key]
    lines = [f"**{disease_key.title()}** — here's the simple rundown of treatment options:\n"]
    for d in drugs:
        lines.append(f"- **{d['name']}** ({d['line']}): {d['typical_role']}. Watch for: {d['common_side_effects']}.")
    lines.append(
        "\nStart with the first-line option unless there's a contraindication, allergy, or it has "
        "failed before — then step up to the next line."
    )
    return "\n".join(lines)


GREETINGS = ("hi", "hello", "hey", "good morning", "good evening")


def _curated_fallback_response(query: str) -> str:
    """The original rule-based lookup over CURATED_TREATMENTS. Used when the
    RAG pipeline can't run for any reason."""
    q = query.strip().lower()
    if not q:
        return "Go ahead, ask me about a condition or a specific drug — I'll keep it simple."

    if q in GREETINGS or any(q.startswith(g) for g in GREETINGS):
        return "Hi! Ask me things like *\"what's first-line for hypertension?\"* or *\"explain metformin\"*."

    drug_hit = _find_drug(q)
    if drug_hit:
        disease_key, drug = drug_hit
        return _explain_drug_simple(drug, disease_key)

    disease_key = _find_disease_key(q)
    if disease_key:
        return _explain_disease_simple(disease_key)

    available = ", ".join(sorted(k.title() for k in CURATED_TREATMENTS.keys()))
    return (
        "I don't have a curated entry that matches that yet. "
        f"Right now I can talk through: {available}.\n\n"
        "You can also ask me to explain a specific drug by name."
    )


def doctor_chat_response(query: str, history: list[dict[str, str]] | None = None) -> str:
    """Answer a doctor's free-text question.

    Tries the RAG pipeline (FAISS retrieval + Gemini 2.5 Flash) first. If the
    index isn't built yet, no API key is configured, or the LLM call fails,
    falls back to the original curated-dictionary lookup rather than crashing
    the page.

    Args:
        query: the doctor's question.
        history: optional prior turns, e.g. st.session_state.doctor_chat, as
            [{"role": "user"/"assistant", "content": "..."}, ...]. Enables
            follow-ups like "what about children?" or "compare it with X".
    """
    query = query.strip()
    if not query:
        return "Go ahead, ask me about a condition or a specific drug — I'll keep it simple."

    if query.lower() in GREETINGS or any(query.lower().startswith(g) for g in GREETINGS):
        return "Hi! Ask me things like *\"what's first-line for hypertension?\"* or *\"explain metformin\"*."

    try:
        from .rag.rag_chat import RagChatConfigError, get_rag_chat
        rag = get_rag_chat()
        return rag.answer(query, history=history)
    except Exception as exc:
        if exc.__class__.__name__ == "RagChatConfigError":
            logger.warning("RAG unavailable, using curated fallback: %s", exc)
        else:
            logger.exception("RAG call failed, using curated fallback.")

    return _curated_fallback_response(query)
