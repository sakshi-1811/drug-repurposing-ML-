"""
Real ML inference for drug repurposing.

This is a Streamlit-free port of the original `ml_predictor.py`. The only
changes from the original are:
  - `st.cache_resource` / `st.cache_data` replaced with `functools.lru_cache`
    (process-lifetime caching, same effect without a Streamlit runtime).
  - Paths now point at `backend/app/data/`.
All scoring logic (the model call itself, the engineered features it's fed)
is untouched.
"""
from functools import lru_cache
from pathlib import Path

import pandas as pd

from .bio_features import gene_overlap_count, class_compat_score

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
MODEL_PATH = DATA_DIR / "drug_ml_model.pkl"
DRUG_PROFILES_PATH = DATA_DIR / "drug_profiles.csv"
METRICS_PATH = DATA_DIR / "model_metrics.json"

DISEASE_NAME_TO_CATEGORY = {
    "rheumatoid arthritis": "Autoimmune", "bipolar disorder": "Psychiatric",
    "prostate cancer": "Oncology", "liver cancer": "Oncology", "gout": "Metabolic",
    "hyperthyroidism": "Endocrine", "asthma": "Respiratory", "atopic dermatitis": "Dermatological",
    "breast cancer": "Oncology", "malaria": "Infectious", "alzheimer disease": "Neurological",
    "colorectal cancer": "Oncology", "lung cancer": "Oncology", "copd": "Respiratory",
    "multiple sclerosis": "Neurological", "major depression": "Psychiatric",
    "depression": "Psychiatric", "psoriasis": "Dermatological", "anemia": "Hematological",
    "influenza": "Infectious", "hypertension": "Cardiovascular", "tuberculosis": "Infectious",
    "osteoporosis": "Musculoskeletal", "coronary artery disease": "Cardiovascular",
    "hypothyroidism": "Endocrine", "hiv": "Infectious", "hematologic cancer": "Oncology",
    "ulcerative colitis": "Autoimmune", "atrial fibrillation": "Cardiovascular",
    "epilepsy": "Neurological", "systemic lupus": "Autoimmune", "schizophrenia": "Psychiatric",
    "heart failure": "Cardiovascular", "type 2 diabetes": "Metabolic",
    "parkinson disease": "Neurological", "crohn disease": "Autoimmune",
    # common-language aliases for conditions that overlap the curated KB
    "common cold": "Infectious", "migraine": "Neurological", "gerd": "Metabolic",
    "allergic rhinitis": "Respiratory", "osteoarthritis": "Musculoskeletal",
    "anxiety disorder": "Psychiatric", "bacterial pneumonia": "Infectious",
    "urinary tract infection": "Infectious", "strep throat": "Infectious",
    "eczema": "Dermatological", "acne": "Dermatological", "covid-19": "Infectious",
}

ALL_CATEGORIES = sorted(set(DISEASE_NAME_TO_CATEGORY.values()))


@lru_cache(maxsize=1)
def load_model():
    import pickle
    with open(MODEL_PATH, "rb") as f:
        data = pickle.load(f)
    if isinstance(data, dict):
        return data["model"], data["label_encoders"]
    return data, {}


@lru_cache(maxsize=1)
def load_drug_profiles() -> pd.DataFrame:
    return pd.read_csv(DRUG_PROFILES_PATH)


@lru_cache(maxsize=1)
def load_metrics() -> dict:
    import json
    try:
        with open(METRICS_PATH) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def guess_category(disease_name: str) -> str | None:
    """Best-effort map from a free-text disease name to one of the 12 trained categories."""
    if not disease_name:
        return None
    key = disease_name.strip().lower()
    if key in DISEASE_NAME_TO_CATEGORY:
        return DISEASE_NAME_TO_CATEGORY[key]
    for name, cat in DISEASE_NAME_TO_CATEGORY.items():
        if name in key or key in name:
            return cat
    return None


def predict_top_drugs(
    disease_category: str,
    disease_severity: int = 3,
    age_group: str = "Adult",
    top_n: int = 3,
) -> pd.DataFrame:
    """Scores every known drug against the given disease context and returns
    the top_n ranked by the model's predicted repurposing probability."""
    model, label_encoders = load_model()
    profiles = load_drug_profiles().copy()

    query = profiles.copy()
    query["disease_category"] = disease_category
    query["disease_severity"] = disease_severity
    query["age_group"] = age_group
    query["num_symptoms"] = 3
    query["gene_overlap_score"] = query.apply(
        lambda r: gene_overlap_count(r["target_proteins"], r["gene_targets"], disease_category), axis=1
    )
    query["class_compat_score"] = query["drug_class"].apply(
        lambda c: class_compat_score(c, disease_category)
    )

    # Encode categorical columns using saved label encoders
    cat_cols = ["drug_class", "disease_category", "clinical_trial_phase", "age_group", "dosage_form"]
    for col in cat_cols:
        if col in label_encoders:
            le = label_encoders[col]
            known = set(le.classes_)
            query[col] = query[col].fillna("Unknown").astype(str).apply(
                lambda v: v if v in known else le.classes_[0]
            )
            query[col] = le.transform(query[col])
    feature_cols = [
        "drug_class", "disease_category", "clinical_trial_phase", "age_group", "dosage_form",
        "drug_similarity_score", "disease_severity", "num_target_proteins", "num_gene_targets",
        "num_symptoms", "num_side_effects", "gene_overlap_score", "class_compat_score",
        "gep_feature_0", "gep_feature_1", "gep_feature_2", "gep_feature_3", "gep_feature_4",
    ]
    proba = model.predict_proba(query[feature_cols])[:, 1]
    profiles["match_probability"] = proba
    ranked = profiles.sort_values("match_probability", ascending=False).head(top_n)
    return ranked[["drug_name", "drug_class", "match_probability", "dosage_form", "clinical_trial_phase"]]
