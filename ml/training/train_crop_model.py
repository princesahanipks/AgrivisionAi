"""
Train and evaluate the Crop Recommendation Random Forest model.
Reproducible script:
  python ml/training/train_crop_model.py
"""

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split

BASE_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = BASE_DIR / "datasets" / "Crop_recommendation.csv"
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "reports"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
TARGET = "label"


def main() -> None:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found at {DATASET_PATH}. Run ml/preprocessing/download_datasets.py first.")

    df = pd.read_csv(DATASET_PATH)
    initial_rows = len(df)
    df = df.dropna(subset=FEATURES + [TARGET]).drop_duplicates().reset_index(drop=True)

    print(f"[INFO] Loaded Crop_recommendation.csv: {initial_rows} rows -> {len(df)} clean rows", flush=True)
    print(f"[INFO] Classes ({df[TARGET].nunique()}): {sorted(df[TARGET].unique().tolist())}", flush=True)

    X = df[FEATURES]
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=None,
        min_samples_split=2,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    # 5-fold cross-validation on training set
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="accuracy", n_jobs=-1)

    y_pred = model.predict(X_test)
    acc = float(accuracy_score(y_test, y_pred))
    prec = float(precision_score(y_test, y_pred, average="macro", zero_division=0))
    rec = float(recall_score(y_test, y_pred, average="macro", zero_division=0))
    f1 = float(f1_score(y_test, y_pred, average="macro", zero_division=0))
    cls_report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)

    print(f"[RESULT] Test Accuracy: {acc:.4f} | Macro F1: {f1:.4f} | CV Mean: {cv_scores.mean():.4f}", flush=True)

    # Save model & metadata
    model_path = MODELS_DIR / "crop_recommendation_rf.joblib"
    joblib.dump(model, model_path)

    metadata = {
        "model_version": "1.0.0",
        "algorithm": "RandomForestClassifier (n_estimators=200)",
        "features": FEATURES,
        "classes": sorted(y.unique().tolist()),
        "dataset": {
            "source": "Crop_recommendation.csv (Atharva Ingle / Kaggle public mirror)",
            "total_rows": len(df),
            "train_rows": len(X_train),
            "test_rows": len(X_test),
        },
        "metrics": {
            "test_accuracy": round(acc, 4),
            "macro_precision": round(prec, 4),
            "macro_recall": round(rec, 4),
            "macro_f1": round(f1, 4),
            "cv_5fold_mean_accuracy": round(float(cv_scores.mean()), 4),
            "cv_5fold_std": round(float(cv_scores.std()), 4),
        },
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }

    meta_path = MODELS_DIR / "crop_recommendation_metadata.json"
    meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    # Save full evaluation report
    eval_report = {**metadata, "classification_report": cls_report}
    (REPORTS_DIR / "crop_evaluation_report.json").write_text(json.dumps(eval_report, indent=2), encoding="utf-8")

    # Plot Confusion Matrix
    labels = sorted(y.unique().tolist())
    cm = confusion_matrix(y_test, y_pred, labels=labels)
    plt.figure(figsize=(12, 10))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Greens", xticklabels=labels, yticklabels=labels)
    plt.title(f"Crop Recommendation Confusion Matrix (Accuracy: {acc * 100:.2f}%)")
    plt.xlabel("Predicted Crop")
    plt.ylabel("Actual Crop")
    plt.xticks(rotation=45, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig(REPORTS_DIR / "crop_confusion_matrix.png", dpi=150)
    plt.close()

    # Plot Feature Importance
    importances = pd.Series(model.feature_importances_, index=FEATURES).sort_values(ascending=True)
    plt.figure(figsize=(8, 5))
    importances.plot(kind="barh", color="#166534")
    plt.title("Crop Recommendation — Feature Importance (Random Forest)")
    plt.xlabel("Importance Score")
    plt.tight_layout()
    plt.savefig(REPORTS_DIR / "crop_feature_importance.png", dpi=150)
    plt.close()

    print(f"[OK] Saved model -> {model_path}", flush=True)
    print(f"[OK] Saved reports -> {REPORTS_DIR}", flush=True)


if __name__ == "__main__":
    main()
