"""Analytics used by the Dashboard endpoints. Ported 1:1 from
pages/2_Dashboard.py's pandas logic, just reshaped into JSON-friendly dicts
instead of st.bar_chart / st.dataframe calls."""
from __future__ import annotations

import pandas as pd

from .curated_treatments import CURATED_TREATMENTS
from .ml_predictor import load_metrics


def _series_to_pairs(s: pd.Series, key_name: str, value_name: str = "count") -> list[dict]:
    return [{key_name: str(k), value_name: int(v)} for k, v in s.items()]


def build_kpis(df: pd.DataFrame) -> dict:
    total_curated = len(CURATED_TREATMENTS)
    total_drugs = len({d["name"] for drugs in CURATED_TREATMENTS.values() for d in drugs})
    total_dataset_diseases = df["disease_name"].nunique() if "disease_name" in df.columns else 0
    avg_severity = (
        float(round(df["disease_severity"].mean(), 1))
        if "disease_severity" in df.columns and not df.empty else None
    )
    return {
        "curated_conditions": total_curated,
        "reference_drugs": total_drugs,
        "dataset_diseases": int(total_dataset_diseases),
        "avg_severity": avg_severity,
    }


def build_model_metrics() -> dict:
    metrics = load_metrics()
    if not metrics:
        return {"available": False}
    return {
        "available": True,
        "model_name": metrics.get("model_name"),
        "test_accuracy": metrics.get("test_accuracy"),
        "test_precision": metrics.get("test_precision"),
        "test_recall": metrics.get("test_recall"),
        "test_roc_auc": metrics.get("test_roc_auc"),
        "n_test": metrics.get("n_test"),
        "n_train": metrics.get("n_train"),
        "confusion_matrix": metrics.get("confusion_matrix"),
        "feature_importance": metrics.get("feature_importance"),
    }


def _build_side_effects(df: pd.DataFrame) -> list[dict]:
    se_counts = df["side_effects"].dropna().astype(str).str.split(r";|,").explode().str.strip()
    se_counts = se_counts[se_counts != ""]
    se_norm = se_counts.str.lower()
    dedup = se_norm.value_counts().head(10)
    return [
        {"effect": str(se_counts[se_norm == i].iloc[0]), "count": int(v)}
        for i, v in dedup.items()
    ]


def _build_drug_similarity(df: pd.DataFrame) -> list[dict]:
    drug_sim = df.groupby("drug_name")["drug_similarity_score"].mean().sort_values(ascending=False).head(10)
    drug_sim = (drug_sim * 100).round(1)
    return [{"drug": str(k), "score": float(v)} for k, v in drug_sim.items()]


def _build_severity(df: pd.DataFrame) -> tuple[list[dict], list[dict]]:
    sev = df["disease_severity"].value_counts().sort_index()
    distribution = [{"level": f"Level {int(k)}", "count": int(v)} for k, v in sev.items()]
    watchlist: list[dict] = []
    if "disease_name" in df.columns:
        high_sev = df[df["disease_severity"] >= 4]
        watchlist = _series_to_pairs(high_sev["disease_name"].value_counts().head(8), "disease")
    return distribution, watchlist


def analyze_dataset(df: pd.DataFrame, table_limit: int = 200) -> dict:
    """Full dashboard payload for a given dataframe (default or uploaded)."""
    result: dict = {
        "kpis": build_kpis(df),
        "model_metrics": build_model_metrics(),
        "has_data": not df.empty,
        "top_diseases": [],
        "severity_distribution": [],
        "age_group_distribution": [],
        "dosage_form_distribution": [],
        "high_severity_watchlist": [],
        "side_effects_top": [],
        "drug_similarity_top": [],
        "table_sample": [],
        "table_total": 0,
        "columns": [],
    }
    if df.empty:
        return result

    result["columns"] = list(df.columns)

    if "disease_name" in df.columns:
        result["top_diseases"] = _series_to_pairs(
            df["disease_name"].value_counts().nlargest(8), "disease"
        )

    if "disease_severity" in df.columns:
        result["severity_distribution"], result["high_severity_watchlist"] = _build_severity(df)

    if "age_group" in df.columns:
        age_order = ["Child", "Adult", "Elderly"]
        ages = df["age_group"].value_counts()
        ages = ages.reindex([k for k in age_order if k in ages.index])
        result["age_group_distribution"] = _series_to_pairs(ages, "age_group")

    if "dosage_form" in df.columns:
        result["dosage_form_distribution"] = _series_to_pairs(
            df["dosage_form"].value_counts(), "form"
        )

    if "side_effects" in df.columns:
        result["side_effects_top"] = _build_side_effects(df)

    if "drug_similarity_score" in df.columns and "drug_name" in df.columns:
        result["drug_similarity_top"] = _build_drug_similarity(df)

    import json as _json

    total = len(df)
    # Round-trip through pandas' own JSON encoder rather than to_dict(), since
    # to_dict() leaves numpy scalar types (int64/float64) in place and those
    # aren't natively JSON-serializable by FastAPI's default encoder.
    sample = _json.loads(df.head(table_limit).fillna("").to_json(orient="records"))
    result["table_sample"] = sample
    result["table_total"] = int(total)

    return result
