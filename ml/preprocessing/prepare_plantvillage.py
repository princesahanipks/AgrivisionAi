"""
Prepare PlantVillage dataset splits without data leakage.
Generates ml/datasets/plantvillage_splits.csv (train 70%, val 15%, test 15%)
and ml/reports/plantvillage_dataset_stats.json.
"""

import json
from pathlib import Path

import pandas as pd
from PIL import Image
from sklearn.model_selection import train_test_split

BASE_DIR = Path(__file__).resolve().parents[1]
COLOR_DIR = BASE_DIR / "datasets" / "PlantVillage-Dataset" / "raw" / "color"
SPLITS_CSV = BASE_DIR / "datasets" / "plantvillage_splits.csv"
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

VALID_EXTS = {".jpg", ".jpeg", ".png"}


def main() -> None:
    if not COLOR_DIR.exists():
        raise FileNotFoundError(f"PlantVillage raw/color not found at {COLOR_DIR}")

    records = []
    corrupted = 0
    class_dirs = sorted([d for d in COLOR_DIR.iterdir() if d.is_dir()])

    print(f"[INFO] Scanning {len(class_dirs)} PlantVillage class directories ...", flush=True)
    for class_dir in class_dirs:
        label = class_dir.name
        for img_path in class_dir.iterdir():
            if img_path.suffix.lower() not in VALID_EXTS:
                continue
            try:
                with Image.open(img_path) as img:
                    img.verify()
                records.append({"filepath": str(img_path), "label": label})
            except Exception:
                corrupted += 1

    df = pd.DataFrame(records)
    print(f"[INFO] Valid images: {len(df)} | Corrupted/skipped: {corrupted}", flush=True)

    # Stratified 70 / 15 / 15 split
    train_df, temp_df = train_test_split(df, test_size=0.30, random_state=42, stratify=df["label"])
    val_df, test_df = train_test_split(temp_df, test_size=0.50, random_state=42, stratify=temp_df["label"])

    train_df = train_df.copy()
    val_df = val_df.copy()
    test_df = test_df.copy()

    train_df["split"] = "train"
    val_df["split"] = "val"
    test_df["split"] = "test"

    full_df = pd.concat([train_df, val_df, test_df], ignore_index=True)
    full_df.to_csv(SPLITS_CSV, index=False)

    stats = {
        "total_images": len(full_df),
        "corrupted_skipped": corrupted,
        "num_classes": int(full_df["label"].nunique()),
        "split_counts": full_df["split"].value_counts().to_dict(),
        "class_distribution": full_df["label"].value_counts().sort_index().to_dict(),
    }
    (REPORTS_DIR / "plantvillage_dataset_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(f"[OK] Saved stratified splits to {SPLITS_CSV}", flush=True)
    print(f"[OK] Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}", flush=True)


if __name__ == "__main__":
    main()
