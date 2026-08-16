"""
DrugRepurpose API — a plain FastAPI port of the Streamlit app's Python logic.

Every endpoint here calls straight into the same modules the Streamlit pages
used (curated_treatments, ml_predictor, chatbot, dashboard analytics); no
business logic was rewritten, only the presentation layer changed from
Streamlit widgets to JSON responses so a separate frontend can drive it.
"""
from __future__ import annotations

import io
import math

import pandas as pd
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .schemas import (
    RecommendRequest, RecommendResponse, CuratedDrug, MlDrug,
    ChatRequest, ChatResponse, DrugDiseaseEntry, DrugFinderResponse,
)
from .services.curated_treatments import lookup_curated, repurposing_score, CURATED_TREATMENTS
from .services.ml_predictor import guess_category, predict_top_drugs, ALL_CATEGORIES
from .services.dataset import load_default_dataset
from .services.chatbot import doctor_chat_response
from .services import dashboard_service
from .services.drug_lookup import list_all_drug_names, get_diseases_for_drug

app = FastAPI(title="DrugRepurpose API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your frontend's origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/diseases")
def list_diseases():
    """All condition names the app knows about, for the search dropdown."""
    df = load_default_dataset()
    dataset_diseases = (
        sorted(df["disease_name"].dropna().unique().tolist())
        if "disease_name" in df.columns else []
    )
    curated_diseases = sorted(CURATED_TREATMENTS.keys())
    all_diseases = sorted(set(d.title() for d in curated_diseases) | set(dataset_diseases))
    return {
        "curated": curated_diseases,
        "dataset": dataset_diseases,
        "all": all_diseases,
    }


@app.get("/api/home-summary")
def home_summary():
    """KPI strip shown on the home / search page."""
    df = load_default_dataset()
    total_drugs_curated = len({d["name"] for drugs in CURATED_TREATMENTS.values() for d in drugs})
    total_dataset_drugs = df["drug_name"].nunique() if "drug_name" in df.columns else 0
    return {
        "curated_conditions": len(CURATED_TREATMENTS),
        "reference_drugs": total_drugs_curated,
        "ml_training_records": len(df),
        "candidate_compounds": int(total_dataset_drugs) if total_dataset_drugs else 0,
    }


@app.post("/api/recommend", response_model=RecommendResponse)
def recommend(req: RecommendRequest):
    disease_name = req.disease_name.strip()
    if not disease_name:
        raise HTTPException(400, "disease_name is required")

    # ---- Curated (rule-based) match ----
    curated = lookup_curated(disease_name)
    curated_source = "none"
    curated_drugs: list[CuratedDrug] = []
    dataset_fallback_text = None

    if curated:
        curated_source = "curated"
        top3 = curated[:3]
        curated_drugs = [
            CuratedDrug(
                name=d["name"], drug_class=d["drug_class"], line=d["line"],
                typical_role=d["typical_role"], common_side_effects=d["common_side_effects"],
                match_score=repurposing_score(d, rank=i),
            )
            for i, d in enumerate(top3)
        ]
    else:
        df = load_default_dataset()
        if "disease_name" in df.columns:
            match = df[df["disease_name"].str.lower() == disease_name.lower()]
            if not match.empty and "known_treatment" in match.columns:
                text = ", ".join(sorted(set(match["known_treatment"].dropna().astype(str))))
                if text:
                    curated_source = "dataset"
                    dataset_fallback_text = text

    # ---- ML model match ----
    guessed_category = guess_category(disease_name)
    chosen_category = req.category_override or guessed_category or ALL_CATEGORIES[0]
    age_group = req.gender if req.gender in ("Male", "Female") else "Adult"
    ml_df = predict_top_drugs(chosen_category, disease_severity=req.severity, age_group=age_group, top_n=3)
    ml_drugs = []
    for _, row in ml_df.iterrows():
        raw_prob = row["match_probability"]
        try:
            prob = float(raw_prob)
        except (ValueError, TypeError):
            prob = 0.0
        if math.isnan(prob) or math.isinf(prob):
            prob = 0.0
        ml_drugs.append(MlDrug(
            drug_name=row["drug_name"], drug_class=row["drug_class"],
            match_probability=prob,
            dosage_form=row["dosage_form"], clinical_trial_phase=row["clinical_trial_phase"],
        ))

    return RecommendResponse(
        disease_name=disease_name,
        curated_source=curated_source,
        curated_drugs=curated_drugs,
        dataset_fallback_text=dataset_fallback_text,
        guessed_category=guessed_category,
        chosen_category=chosen_category,
        all_categories=ALL_CATEGORIES,
        ml_drugs=ml_drugs,
    )


@app.get("/api/drugs")
def list_drugs():
    """All unique drug names in the dataset, for the Drug -> Disease
    Finder's searchable dropdown."""
    return {"drugs": list_all_drug_names()}


@app.get("/api/drug-diseases", response_model=DrugFinderResponse)
def drug_diseases(drug_name: str):
    """Reverse lookup: every disease a given drug is associated with,
    de-duplicated and sorted by confidence score, plus summary stats for
    the page's KPI card."""
    drug_name = drug_name.strip()
    if not drug_name:
        raise HTTPException(400, "drug_name is required")

    diseases = get_diseases_for_drug(drug_name)

    confidences = [d["confidence_score"] for d in diseases if d["confidence_score"] is not None]
    similarities = [d["drug_similarity_score"] for d in diseases if d["drug_similarity_score"] is not None]
    avg_confidence = sum(confidences) / len(confidences) if confidences else None
    avg_similarity = sum(similarities) / len(similarities) if similarities else None

    return DrugFinderResponse(
        drug_name=drug_name,
        diseases_found=len(diseases),
        avg_confidence_score=avg_confidence,
        avg_drug_similarity=avg_similarity,
        diseases=[DrugDiseaseEntry(**d) for d in diseases],
    )


@app.get("/api/dashboard")
def dashboard_default():
    """Dashboard analytics computed on the bundled reference dataset."""
    df = load_default_dataset()
    return dashboard_service.analyze_dataset(df)


@app.post("/api/dashboard/upload")
async def dashboard_upload(file: UploadFile = File(...)):
    """Dashboard analytics computed on a doctor-uploaded CSV instead."""
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Please upload a .csv file")
    raw = await file.read()
    try:
        with io.BytesIO(raw) as buf:
            df = pd.read_csv(buf)
    except Exception:
        raise HTTPException(400, "Couldn't read that CSV. Make sure it's a valid, comma-separated file.")
    return dashboard_service.analyze_dataset(df)


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    message = req.message.strip()
    if not message:
        raise HTTPException(400, "message is required")
    history = [{"role": m.role, "content": m.content} for m in req.history]

    # doctor_chat_response already tries RAG then falls back internally; we
    # just re-detect which path it took so the UI can show a badge.
    from .services.chatbot import GREETINGS
    used_rag = True
    try:
        from .services.rag.rag_chat import get_rag_chat
        get_rag_chat()  # raises RagChatConfigError if unavailable
    except Exception:
        used_rag = False

    reply = doctor_chat_response(message, history=history)
    is_greeting = message.lower() in GREETINGS or any(message.lower().startswith(g) for g in GREETINGS)
    source = "rag" if (used_rag and not is_greeting) else "curated_fallback"
    return ChatResponse(reply=reply, source=source)
