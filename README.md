 # DrugRepurpose — standalone React + FastAPI app

A full port of the original Streamlit app into a proper separate
frontend/backend split:

- **`backend/`** — FastAPI. Same Python logic as before (curated lookup,
  the trained ML repurposing model, dataset analytics, RAG doctor-chat) —
  just wrapped in JSON endpoints instead of Streamlit widgets.
- **`frontend/`** — React + TypeScript + Tailwind + shadcn-style components.
  Four pages: Search, Recommendation Results, Dashboard, Doctor Chat.

Nothing here runs inside Streamlit anymore — it's two ordinary processes
(`uvicorn` and `vite`) talking over HTTP, exactly like a normal web app.

## Quick start

**Terminal 1 — backend:**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 — frontend:**
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

Doctor Chat's live RAG/Gemini answers are optional — without a
`GOOGLE_API_KEY` and a built FAISS index, it automatically falls back to
the curated-lookup responses (see `backend/README.md` for the one-time
index build step).

## What changed vs. the Streamlit version

- `common.py`'s Streamlit caching (`st.cache_data`/`st.cache_resource`) was
  replaced with plain `functools.lru_cache` in the backend — same effect,
  no Streamlit runtime required.
- The sidebar CSV upload became a real file upload endpoint
  (`POST /api/dashboard/upload`) instead of `st.session_state`.
- Every page's HTML/CSS was rebuilt as React components with Tailwind,
  keeping the same clinical navy/teal identity, plus one added signature
  element — an animated ECG-line divider — as the app's visual throughline.
- All scoring/matching logic (curated rule-based score, the trained
  classifier, dataset analytics) is untouched; only the presentation layer
  moved from Streamlit to REST + React.
