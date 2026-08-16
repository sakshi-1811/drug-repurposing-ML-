"""Reverse lookup for the "Drug -> Disease Finder" page.

Given a drug name, return every disease associated with it in the bundled
reference dataset. This is the mirror image of the existing Disease -> Drug
flow (curated_treatments.py / ml_predictor.py) — same dataset, same loader
(dataset.load_default_dataset), just read the other way round. No new data
source and no duplicated CSV-loading logic.
"""
from __future__ import annotations

import math
from functools import lru_cache

from .dataset import load_default_dataset

REQUIRED_COLUMNS = {"drug_name", "disease_name"}


def _clean_text(value) -> str:
    """Coerce NaN/None/empty into a safe display string so a partially
    missing row never breaks the API response or the UI."""
    if value is None:
        return "N/A"
    if isinstance(value, float) and math.isnan(value):
        return "N/A"
    text = str(value).strip()
    return text if text and text.lower() != "nan" else "N/A"


def _clean_float(value) -> float | None:
    """Coerce a numeric column into a plain float, or None if missing/
    unparseable — lets the frontend decide how to render a gap."""
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(parsed) else parsed


@lru_cache(maxsize=1)
def list_all_drug_names() -> list[str]:
    """All unique drug names in the dataset, alphabetically sorted — powers
    the searchable dropdown on the Drug -> Disease Finder page. Cached since
    the bundled dataset doesn't change at runtime."""
    df = load_default_dataset()
    if "drug_name" not in df.columns:
        return []
    return sorted(df["drug_name"].dropna().astype(str).unique().tolist())


def get_diseases_for_drug(drug_name: str) -> list[dict]:
    """All diseases linked to `drug_name`, de-duplicated by disease name and
    sorted by confidence score (highest first). Returns [] if the drug isn't
    in the dataset or the dataset is missing required columns."""
    df = load_default_dataset()
    if not REQUIRED_COLUMNS.issubset(df.columns):
        return []

    matches = df[df["drug_name"].astype(str).str.lower() == drug_name.strip().lower()]
    if matches.empty:
        return []

    # Same disease can appear more than once (e.g. multiple trial records);
    # keep one row per disease name.
    matches = matches.drop_duplicates(subset=["disease_name"])

    diseases = []
    for _, row in matches.iterrows():
        diseases.append({
            "disease_name": _clean_text(row.get("disease_name")),
            "disease_category": _clean_text(row.get("disease_category")),
            "symptoms": _clean_text(row.get("symptoms")),
            "confidence_score": _clean_float(row.get("confidence_score")),
            "clinical_trial_phase": _clean_text(row.get("clinical_trial_phase")),
            "drug_similarity_score": _clean_float(row.get("drug_similarity_score")),
            "side_effects": _clean_text(row.get("side_effects")),
            "target_proteins": _clean_text(row.get("target_proteins")),
            "gene_targets": _clean_text(row.get("gene_targets")),
        })

    diseases.sort(key=lambda d: d["confidence_score"] or 0.0, reverse=True)
    return diseases
