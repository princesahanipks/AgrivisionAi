"""
Train and evaluate Plant Disease Detection model using Transfer Learning (MobileNetV2).
Reproducible script:
  python ml/training/train_disease_model.py
"""

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
import seaborn as sns
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms

BASE_DIR = Path(__file__).resolve().parents[1]
SPLITS_CSV = BASE_DIR / "datasets" / "plantvillage_splits.csv"
PLANTDOC_TEST_DIR = BASE_DIR / "datasets" / "PlantDoc-Dataset" / "test"
MODELS_DIR = BASE_DIR / "models"
REPORTS_DIR = BASE_DIR / "reports"
MODELS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


class PlantDataset(Dataset):
    def __init__(self, df: pd.DataFrame, class_to_idx: dict[str, int], transform=None):
        self.filepaths = df["filepath"].tolist()
        self.labels = [class_to_idx[lbl] for lbl in df["label"].tolist()]
        self.transform = transform

    def __len__(self) -> int:
        return len(self.filepaths)

    def __getitem__(self, idx: int):
        with Image.open(self.filepaths[idx]) as img:
            rgb = img.convert("RGB")
            if self.transform:
                rgb = self.transform(rgb)
        return rgb, self.labels[idx]


def run_epoch(model, loader, criterion, optimizer=None, device=torch.device("cpu")):
    is_train = optimizer is not None
    model.train() if is_train else model.eval()

    total_loss = 0.0
    correct = 0
    total = 0

    with torch.set_grad_enabled(is_train):
        for batch_idx, (images, targets) in enumerate(loader):
            images, targets = images.to(device), targets.to(device)
            if is_train:
                optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, targets)
            if is_train:
                loss.backward()
                optimizer.step()

            total_loss += loss.item() * images.size(0)
            preds = outputs.argmax(dim=1)
            correct += (preds == targets).sum().item()
            total += images.size(0)

            if is_train and (batch_idx + 1) % 100 == 0:
                print(
                    f"    batch {batch_idx + 1}/{len(loader)} | loss: {total_loss / total:.4f} | acc: {correct / total:.4f}",
                    flush=True,
                )

    return total_loss / max(total, 1), correct / max(total, 1)


def evaluate_plantdoc(model, class_names: list[str], eval_transform, device) -> dict | None:
    """
    Evaluate real-world field generalization on PlantDoc test images for overlapping classes.
    """
    if not PLANTDOC_TEST_DIR.exists():
        return None

    # Map PlantDoc folder names (lowercased, normalized) to PlantVillage class indices
    pv_norm = {}
    for idx, name in enumerate(class_names):
        norm = name.lower().replace("___", " ").replace("_", " ").replace(",", "").replace("(including sour)", "").strip()
        pv_norm[norm] = idx

    matched_files = []
    matched_labels = []
    for folder in PLANTDOC_TEST_DIR.iterdir():
        if not folder.is_dir():
            continue
        fnorm = folder.name.lower().replace("_", " ").strip()
        # Try exact or substring match
        target_idx = pv_norm.get(fnorm)
        if target_idx is None:
            for k, v in pv_norm.items():
                if fnorm in k or k in fnorm:
                    target_idx = v
                    break
        if target_idx is not None:
            for img_p in folder.iterdir():
                if img_p.suffix.lower() in {".jpg", ".jpeg", ".png"}:
                    matched_files.append(str(img_p))
                    matched_labels.append(target_idx)

    if not matched_files:
        return None

    model.eval()
    preds = []
    with torch.no_grad():
        for fp in matched_files:
            try:
                with Image.open(fp) as img:
                    t = eval_transform(img.convert("RGB")).unsqueeze(0).to(device)
                out = model(t)
                preds.append(int(out.argmax(dim=1).item()))
            except Exception:
                preds.append(-1)

    valid = [(y, p) for y, p in zip(matched_labels, preds) if p != -1]
    y_true = [y for y, _ in valid]
    y_pred = [p for _, p in valid]
    acc = float(accuracy_score(y_true, y_pred)) if y_true else 0.0
    return {
        "evaluated_images": len(y_true),
        "accuracy": round(acc, 4),
        "note": (
            "PlantDoc contains unconstrained real-world field photos with cluttered backgrounds, "
            "explaining domain shift compared to PlantVillage lab-style leaf images."
        ),
    }


def main() -> None:
    if not SPLITS_CSV.exists():
        raise FileNotFoundError(f"Splits CSV not found at {SPLITS_CSV}. Run prepare_plantvillage.py first.")

    torch.set_num_threads(min(8, torch.get_num_threads() or 8))
    device = torch.device("cpu")

    df = pd.read_csv(SPLITS_CSV)
    class_names = sorted(df["label"].unique().tolist())
    class_to_idx = {c: i for i, c in enumerate(class_names)}
    num_classes = len(class_names)

    train_df = df[df["split"] == "train"].reset_index(drop=True)
    val_df = df[df["split"] == "val"].reset_index(drop=True)
    test_df = df[df["split"] == "test"].reset_index(drop=True)

    print(
        f"[INFO] PlantVillage classes: {num_classes} | Train: {len(train_df)} | Val: {len(val_df)} | Test: {len(test_df)}",
        flush=True,
    )

    train_transform = transforms.Compose(
        [
            transforms.Resize((224, 224)),
            transforms.RandomHorizontalFlip(),
            transforms.RandomVerticalFlip(p=0.2),
            transforms.RandomRotation(20),
            transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.15),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )
    eval_transform = transforms.Compose(
        [
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )

    train_loader = DataLoader(
        PlantDataset(train_df, class_to_idx, train_transform),
        batch_size=64,
        shuffle=True,
        num_workers=0,
    )
    val_loader = DataLoader(
        PlantDataset(val_df, class_to_idx, eval_transform),
        batch_size=64,
        shuffle=False,
        num_workers=0,
    )
    test_loader = DataLoader(
        PlantDataset(test_df, class_to_idx, eval_transform),
        batch_size=64,
        shuffle=False,
        num_workers=0,
    )

    model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.3),
        nn.Linear(in_features, num_classes),
    )
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()
    history = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}
    best_val_acc = 0.0
    model_path = MODELS_DIR / "plant_disease_mobilenetv2.pt"

    # Stage 1: Train classifier head with frozen backbone
    print("[STAGE 1] Training classifier head (backbone frozen)...", flush=True)
    for param in model.features.parameters():
        param.requires_grad = False

    optimizer = torch.optim.AdamW(model.classifier.parameters(), lr=1e-3, weight_decay=1e-4)
    for epoch in range(1, 3):
        t0 = time.time()
        tr_loss, tr_acc = run_epoch(model, train_loader, criterion, optimizer, device)
        va_loss, va_acc = run_epoch(model, val_loader, criterion, None, device)
        history["train_loss"].append(round(tr_loss, 4))
        history["train_acc"].append(round(tr_acc, 4))
        history["val_loss"].append(round(va_loss, 4))
        history["val_acc"].append(round(va_acc, 4))
        print(
            f"  Epoch {epoch}/2 ({time.time() - t0:.1f}s) | Train Loss: {tr_loss:.4f} Acc: {tr_acc:.4f} | Val Loss: {va_loss:.4f} Acc: {va_acc:.4f}",
            flush=True,
        )
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            torch.save({"model_state_dict": model.state_dict(), "class_names": class_names}, model_path)

    # Stage 2: Fine-tune top feature blocks + classifier
    print("[STAGE 2] Fine-tuning top MobileNetV2 blocks (features[14:])...", flush=True)
    for param in model.features[14:].parameters():
        param.requires_grad = True

    optimizer = torch.optim.AdamW(
        [
            {"params": model.features[14:].parameters(), "lr": 1e-4},
            {"params": model.classifier.parameters(), "lr": 3e-4},
        ],
        weight_decay=1e-4,
    )
    for epoch in range(3, 5):
        t0 = time.time()
        tr_loss, tr_acc = run_epoch(model, train_loader, criterion, optimizer, device)
        va_loss, va_acc = run_epoch(model, val_loader, criterion, None, device)
        history["train_loss"].append(round(tr_loss, 4))
        history["train_acc"].append(round(tr_acc, 4))
        history["val_loss"].append(round(va_loss, 4))
        history["val_acc"].append(round(va_acc, 4))
        print(
            f"  Epoch {epoch}/4 ({time.time() - t0:.1f}s) | Train Loss: {tr_loss:.4f} Acc: {tr_acc:.4f} | Val Loss: {va_loss:.4f} Acc: {va_acc:.4f}",
            flush=True,
        )
        if va_acc > best_val_acc:
            best_val_acc = va_acc
            torch.save({"model_state_dict": model.state_dict(), "class_names": class_names}, model_path)

    # Load best weights for final test evaluation
    best_ckpt = torch.load(model_path, map_location=device, weights_only=True)
    model.load_state_dict(best_ckpt["model_state_dict"])
    model.eval()

    y_true, y_pred = [], []
    with torch.no_grad():
        for images, targets in test_loader:
            outputs = model(images.to(device))
            preds = outputs.argmax(dim=1).cpu().tolist()
            y_pred.extend(preds)
            y_true.extend(targets.tolist())

    test_acc = float(accuracy_score(y_true, y_pred))
    test_f1 = float(f1_score(y_true, y_pred, average="macro", zero_division=0))
    cls_report = classification_report(y_true, y_pred, target_names=class_names, output_dict=True, zero_division=0)
    plantdoc_eval = evaluate_plantdoc(model, class_names, eval_transform, device)

    print(f"[RESULT] PlantVillage Test Accuracy: {test_acc:.4f} | Macro F1: {test_f1:.4f}", flush=True)
    if plantdoc_eval:
        print(f"[RESULT] PlantDoc Real-World Eval: {plantdoc_eval}", flush=True)

    metadata = {
        "model_version": "1.0.0",
        "architecture": "MobileNetV2 (ImageNet pretrained, fine-tuned)",
        "input_size": [224, 224],
        "num_classes": num_classes,
        "class_names": class_names,
        "dataset": {
            "name": "PlantVillage (raw/color)",
            "source": "https://github.com/spMohanty/PlantVillage-Dataset",
            "train_images": len(train_df),
            "val_images": len(val_df),
            "test_images": len(test_df),
        },
        "metrics": {
            "best_val_accuracy": round(best_val_acc, 4),
            "test_accuracy": round(test_acc, 4),
            "test_macro_f1": round(test_f1, 4),
            "plantdoc_real_world_eval": plantdoc_eval,
        },
        "training_history": history,
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }

    (MODELS_DIR / "plant_disease_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    (REPORTS_DIR / "disease_evaluation_report.json").write_text(
        json.dumps({**metadata, "classification_report": cls_report}, indent=2), encoding="utf-8"
    )

    # Training curves plot
    epochs = list(range(1, len(history["train_acc"]) + 1))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
    ax1.plot(epochs, history["train_acc"], marker="o", label="Train Acc")
    ax1.plot(epochs, history["val_acc"], marker="s", label="Val Acc")
    ax1.set_title("Plant Disease Model — Accuracy")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Accuracy")
    ax1.legend()
    ax1.grid(alpha=0.3)

    ax2.plot(epochs, history["train_loss"], marker="o", label="Train Loss")
    ax2.plot(epochs, history["val_loss"], marker="s", label="Val Loss")
    ax2.set_title("Plant Disease Model — Loss")
    ax2.set_xlabel("Epoch")
    ax2.set_ylabel("Cross-Entropy Loss")
    ax2.legend()
    ax2.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(REPORTS_DIR / "disease_training_curves.png", dpi=150)
    plt.close()

    # Confusion matrix plot
    cm = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(16, 14))
    sns.heatmap(cm, cmap="Greens", xticklabels=class_names, yticklabels=class_names)
    plt.title(f"PlantVillage Test Confusion Matrix (Acc: {test_acc * 100:.2f}%)")
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.xticks(rotation=90, fontsize=7)
    plt.yticks(rotation=0, fontsize=7)
    plt.tight_layout()
    plt.savefig(REPORTS_DIR / "disease_confusion_matrix.png", dpi=150)
    plt.close()

    print(f"[OK] Saved model -> {model_path}", flush=True)


if __name__ == "__main__":
    main()
