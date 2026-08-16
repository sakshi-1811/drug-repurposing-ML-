"""
Retrain and save drug_ml_model.pkl using the currently installed scikit-learn.
Run from the backend directory with the venv active:
    python retrain_model.py
"""
import ast
import json
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import (accuracy_score, confusion_matrix, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.inspection import permutation_importance
from sklearn.preprocessing import LabelEncoder

DATA_DIR = Path(__file__).parent / "app" / "data"
DATASET  = DATA_DIR / "drug_repurposing_dataset.csv"
MODEL    = DATA_DIR / "drug_ml_model.pkl"
METRICS  = DATA_DIR / "model_metrics.json"

FEATURE_COLS = [
    "drug_class", "disease_category", "clinical_trial_phase", "age_group",
    "dosage_form", "drug_similarity_score", "disease_severity",
    "num_target_proteins", "num_gene_targets", "num_symptoms",
    "num_side_effects", "gene_overlap_score", "class_compat_score",
    "gep_feature_0", "gep_feature_1", "gep_feature_2", "gep_feature_3", "gep_feature_4",
]
TARGET = "repurposed_label"


def parse_gep(val):
    try:
        return ast.literal_eval(str(val))
    except Exception:
        return [0.0, 0.0, 0.0, 0.0, 0.0]


CAT_COLS = ["drug_class", "disease_category", "clinical_trial_phase", "age_group", "dosage_form"]


def engineer(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    gep = df["gene_expression_profile"].apply(parse_gep)
    for i in range(5):
        df[f"gep_feature_{i}"] = gep.apply(lambda x: x[i] if len(x) > i else 0.0)

    df["num_target_proteins"] = df["target_proteins"].fillna("").apply(lambda x: len(str(x).split(";")) if x else 0)
    df["num_gene_targets"]    = df["gene_targets"].fillna("").apply(lambda x: len(str(x).split(";")) if x else 0)
    df["num_symptoms"]        = df["symptoms"].fillna("").apply(lambda x: len(str(x).split(";")) if x else 0)
    df["num_side_effects"]    = df["side_effects"].fillna("").apply(lambda x: len(str(x).split(";")) if x else 0)

    df["gene_overlap_score"] = (df["num_gene_targets"] * df["num_target_proteins"]).clip(0, 10)
    df["class_compat_score"] = df["drug_similarity_score"].fillna(0.0)

    label_encoders = {}
    for col in CAT_COLS:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col].fillna("Unknown").astype(str))
        label_encoders[col] = le

    return df, label_encoders


def main():
    print("Loading dataset...")
    df = pd.read_csv(DATASET)
    df, label_encoders = engineer(df)

    X = df[FEATURE_COLS].fillna(0)
    y = df[TARGET].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("Training HistGradientBoostingClassifier...")
    model = HistGradientBoostingClassifier(max_iter=200, random_state=42)
    model.fit(X_train, y_train)

    y_pred  = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]

    cv_auc = cross_val_score(model, X, y, cv=5, scoring="roc_auc").mean()

    metrics = {
        "model_name":      "HistGradientBoosting",
        "cv_roc_auc_mean": round(float(cv_auc), 4),
        "test_accuracy":   round(float(accuracy_score(y_test, y_pred)), 4),
        "test_precision":  round(float(precision_score(y_test, y_pred)), 4),
        "test_recall":     round(float(recall_score(y_test, y_pred)), 4),
        "test_roc_auc":    round(float(roc_auc_score(y_test, y_proba)), 4),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        "n_train": int(len(X_train)),
        "n_test":  int(len(X_test)),
        "feature_importance": [
            {"feature": f, "importance": round(float(v), 4)}
            for f, v in zip(
                FEATURE_COLS,
                permutation_importance(model, X_test, y_test, n_repeats=5, random_state=42).importances_mean,
            )
        ],
    }

    print("Saving model and metrics...")
    with open(MODEL, "wb") as f:
        pickle.dump({"model": model, "label_encoders": label_encoders}, f)
    with open(METRICS, "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"Done. test_accuracy={metrics['test_accuracy']}, test_roc_auc={metrics['test_roc_auc']}")


if __name__ == "__main__":
    main()
