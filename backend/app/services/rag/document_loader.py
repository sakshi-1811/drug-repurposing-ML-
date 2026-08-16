"""Turns the two project CSVs into LangChain ``Document`` objects.

Each row becomes a self-contained, human-readable "card" describing a drug
(and, for the repurposing dataset, a drug-disease pairing). Rich metadata is
attached to every document so the retriever can filter/cite precisely.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import pandas as pd
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    DRUG_PROFILES_CSV,
    REPURPOSING_DATASET_CSV,
)

logger = logging.getLogger(__name__)


def _clean(value: Any) -> str:
    """Normalize a pandas cell to a display-friendly string."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return "unknown"
    text = str(value).strip()
    return text if text else "unknown"


def _load_drug_profiles(csv_path: Path) -> list[Document]:
    """Build one Document per row of drug_profiles.csv (drug-level facts)."""
    if not csv_path.exists():
        logger.warning("drug_profiles.csv not found at %s — skipping.", csv_path)
        return []

    df = pd.read_csv(csv_path)
    documents: list[Document] = []

    for _, row in df.iterrows():
        drug_name = _clean(row.get("drug_name"))
        drug_class = _clean(row.get("drug_class"))
        target_proteins = _clean(row.get("target_proteins"))
        gene_targets = _clean(row.get("gene_targets"))
        dosage_form = _clean(row.get("dosage_form"))
        trial_phase = _clean(row.get("clinical_trial_phase"))
        num_side_effects = _clean(row.get("num_side_effects"))

        page_content = (
            f"Drug: {drug_name}\n"
            f"Drug class: {drug_class}\n"
            f"Target proteins: {target_proteins}\n"
            f"Gene targets: {gene_targets}\n"
            f"Dosage form: {dosage_form}\n"
            f"Clinical trial phase: {trial_phase}\n"
            f"Reported number of side effects tracked: {num_side_effects}\n"
        )

        metadata = {
            "source": "drug_profiles.csv",
            "doc_type": "drug_profile",
            "drug_name": drug_name,
            "drug_class": drug_class,
            "target_proteins": target_proteins,
            "gene_targets": gene_targets,
            "trial_phase": trial_phase,
        }
        documents.append(Document(page_content=page_content, metadata=metadata))

    logger.info("Loaded %d documents from drug_profiles.csv", len(documents))
    return documents


def _load_repurposing_dataset(csv_path: Path) -> list[Document]:
    """Build one Document per row of drug_repurposing_dataset_v2.csv
    (drug-disease pairing facts, including repurposing evidence)."""
    if not csv_path.exists():
        logger.warning("drug_repurposing_dataset_v2.csv not found at %s — skipping.", csv_path)
        return []

    df = pd.read_csv(csv_path)
    documents: list[Document] = []

    for _, row in df.iterrows():
        drug_name = _clean(row.get("drug_name"))
        disease_name = _clean(row.get("disease_name"))
        disease_category = _clean(row.get("disease_category"))
        drug_class = _clean(row.get("drug_class"))
        target_proteins = _clean(row.get("target_proteins"))
        gene_targets = _clean(row.get("gene_targets"))
        symptoms = _clean(row.get("symptoms")).replace(";", ", ")
        pathway = _clean(row.get("pathway"))
        known_treatment = _clean(row.get("known_treatment"))
        repurposed_label = _clean(row.get("repurposed_label"))
        confidence_score = _clean(row.get("confidence_score"))
        trial_phase = _clean(row.get("clinical_trial_phase"))
        side_effects = _clean(row.get("side_effects")).replace(";", ", ")
        severity = _clean(row.get("disease_severity"))
        age_group = _clean(row.get("age_group"))
        dosage_form = _clean(row.get("dosage_form"))

        is_repurposed = repurposed_label.strip() == "1"
        relationship = "a REPURPOSED (non-traditional) use" if is_repurposed else "a STANDARD/known use"

        page_content = (
            f"Drug: {drug_name} ({drug_class})\n"
            f"Disease: {disease_name} [{disease_category}]\n"
            f"Relationship: this record represents {relationship} of {drug_name} for {disease_name}.\n"
            f"Repurposing confidence score (model-estimated, 0-1): {confidence_score}\n"
            f"Typical symptoms of {disease_name}: {symptoms}\n"
            f"Target proteins / gene targets: {target_proteins} / {gene_targets}\n"
            f"Biological pathway involved: {pathway}\n"
            f"Known/standard treatment category: {known_treatment}\n"
            f"Reported side effects: {side_effects}\n"
            f"Clinical trial phase: {trial_phase}\n"
            f"Typical disease severity (1-5 scale): {severity}\n"
            f"Age group most represented: {age_group}\n"
            f"Dosage form: {dosage_form}\n"
        )

        metadata = {
            "source": "drug_repurposing_dataset_v2.csv",
            "doc_type": "repurposing_record",
            "drug_name": drug_name,
            "disease_name": disease_name,
            "disease_category": disease_category,
            "drug_class": drug_class,
            "is_repurposed": is_repurposed,
            "trial_phase": trial_phase,
        }
        documents.append(Document(page_content=page_content, metadata=metadata))

    logger.info("Loaded %d documents from drug_repurposing_dataset_v2.csv", len(documents))
    return documents


def load_all_documents() -> list[Document]:
    """Load and lightly chunk every source CSV into LangChain Documents.

    Chunking is applied defensively: most rows are short enough to stay as a
    single chunk, but the splitter guards against any unusually long field
    blowing past a reasonable embedding input size.
    """
    raw_documents = _load_drug_profiles(DRUG_PROFILES_CSV) + _load_repurposing_dataset(
        REPURPOSING_DATASET_CSV
    )

    if not raw_documents:
        logger.warning("No source documents were loaded — check documents/ paths.")
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunked = splitter.split_documents(raw_documents)
    logger.info("Total chunks after splitting: %d (from %d raw documents)", len(chunked), len(raw_documents))
    return chunked
