# DrugRepurpose API (FastAPI)

This is a Streamlit-free port of the original app's Python logic (curated
lookup, the trained ML repurposing model, dataset analytics, and the RAG
doctor-chat pipeline), exposed as a JSON REST API for the separate React
frontend in `../frontend`.

## Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Optional — only needed for the Doctor Chat's live RAG pipeline (Gemini).
Without this, Doctor Chat still works using the curated fallback:

```bash
export GOOGLE_API_KEY=your-key-here     # Windows: set GOOGLE_API_KEY=...
python -m app.services.rag.build_vector_db   # builds the FAISS index once
```

## Run

```bash
uvicorn app.main:app --reload --port 8000
```

API docs (interactive): http://localhost:8000/docs

## Endpoints

| Method | Path                     | Purpose                                          |
|--------|--------------------------|---------------------------------------------------|
| GET    | /api/health              | liveness check                                    |
| GET    | /api/diseases            | condition list for the search dropdown            |
| GET    | /api/home-summary        | home page KPI strip                               |
| POST   | /api/recommend           | curated + ML drug recommendations for a condition |
| GET    | /api/dashboard           | analytics over the bundled reference dataset      |
| POST   | /api/dashboard/upload    | analytics over an uploaded patient CSV            |
| POST   | /api/chat                | Doctor Chat (RAG, falls back to curated lookup)   |

CORS is wide open (`allow_origins=["*"]`) for local development — restrict
this to your deployed frontend's origin before shipping.
