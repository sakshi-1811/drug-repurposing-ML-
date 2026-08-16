"""Loads the bundled reference dataset (equivalent to common.load_disease_data
in the original Streamlit app, minus the session-state upload override, which
is now handled per-request in the dashboard endpoints instead of globally)."""
from functools import lru_cache
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DEFAULT_CSV_PATH = DATA_DIR / "drug_repurposing_dataset.csv"


@lru_cache(maxsize=1)
def load_default_dataset() -> pd.DataFrame:
    try:
        return pd.read_csv(DEFAULT_CSV_PATH)
    except Exception:
        return pd.DataFrame()
