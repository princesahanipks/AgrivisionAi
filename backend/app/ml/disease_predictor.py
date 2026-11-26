"""
Real PyTorch MobileNetV2 inference service for Plant Disease Detection.
Loads trained weights and class metadata exported by ml/training/train_disease_model.py.
"""

import json
import logging
from pathlib import Path
from typing import Any

from PIL import Image
import torch
import torch.nn as nn
from torchvision import models, transforms

from app.core.config import get_settings
from app.services.knowledge_base import get_disease_guidance, parse_plantvillage_label

logger = logging.getLogger("agrivision.ml.disease")

CONFIDENCE_UNCERTAIN_THRESHOLD = 0.60


class PlantDiseasePredictor:
    def __init__(self) -> None:
        self.model: nn.Module | None = None
        self.class_names: list[str] = []
        self.metadata: dict[str, Any] = {}
        self.device = torch.device("cpu")
        self.transform = transforms.Compose(
            [
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ]
        )
        self.loaded = False

    def load(self) -> bool:
        settings = get_settings()
        model_path = Path(settings.DISEASE_MODEL_PATH)
        meta_path = Path(settings.DISEASE_METADATA_PATH)

        if not model_path.exists() or not meta_path.exists():
            logger.warning(
                "Plant disease model or metadata not found (%s, %s). Train the model first.",
                model_path,
                meta_path,
            )
            self.loaded = False
            return False

        with meta_path.open("r", encoding="utf-8") as f:
            self.metadata = json.load(f)

        self.class_names = self.metadata.get("class_names", [])
        num_classes = len(self.class_names)
        if num_classes == 0:
            raise ValueError("Disease model metadata contains no class_names.")

        model = models.mobilenet_v2(weights=None)
        in_features = model.classifier[1].in_features
        model.classifier = nn.Sequential(
            nn.Dropout(p=0.3),
            nn.Linear(in_features, num_classes),
        )

        checkpoint = torch.load(model_path, map_location=self.device, weights_only=True)
        state_dict = checkpoint.get("model_state_dict", checkpoint)
        model.load_state_dict(state_dict)
        model.eval()

        self.model = model
        self.loaded = True
        logger.info("Loaded PlantDiseasePredictor (%d classes) from %s", num_classes, model_path)
        return True

    def predict(self, image_path: Path) -> dict[str, Any]:
        if not self.loaded or self.model is None:
            if not self.load():
                raise RuntimeError(
                    "Plant disease detection model is not loaded. Run ml/training/train_disease_model.py first."
                )

        with Image.open(image_path) as img:
            rgb_img = img.convert("RGB")
            tensor = self.transform(rgb_img).unsqueeze(0).to(self.device)

        with torch.no_grad():
            logits = self.model(tensor)
            probs = torch.softmax(logits, dim=1)[0]

        top_k = min(3, len(self.class_names))
        top_probs, top_indices = torch.topk(probs, k=top_k)

        top_predictions: list[dict[str, Any]] = []
        for prob, idx in zip(top_probs.tolist(), top_indices.tolist()):
            raw_lbl = self.class_names[idx]
            p_name, d_name, _ = parse_plantvillage_label(raw_lbl)
            top_predictions.append(
                {
                    "raw_label": raw_lbl,
                    "plant_name": p_name,
                    "disease_name": d_name,
                    "confidence": round(float(prob), 4),
                }
            )

        best = top_predictions[0]
        raw_label = best["raw_label"]
        plant_name, disease_name, is_healthy = parse_plantvillage_label(raw_label)
        confidence = best["confidence"]

        is_uncertain = confidence < CONFIDENCE_UNCERTAIN_THRESHOLD
        uncertainty_reason = None
        if is_uncertain:
            uncertainty_reason = (
                f"Low prediction confidence ({confidence * 100:.1f}% < {CONFIDENCE_UNCERTAIN_THRESHOLD * 100:.0f}%). "
                "The image may be blurry, poorly lit, or outside the 38 PlantVillage supported crop-disease classes."
            )

        guidance = get_disease_guidance(disease_name, is_healthy)

        return {
            "plant_name": plant_name,
            "disease_name": disease_name,
            "raw_label": raw_label,
            "confidence": confidence,
            "is_healthy": is_healthy,
            "is_uncertain": is_uncertain,
            "uncertainty_reason": uncertainty_reason,
            "symptoms": guidance["symptoms"],
            "management_practices": guidance["management"],
            "prevention_tips": guidance["prevention"],
            "top_predictions": top_predictions,
        }


disease_predictor = PlantDiseasePredictor()
