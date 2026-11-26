"""
Real Scikit-Learn Random Forest inference service for Crop Recommendation.
Loads trained joblib pipeline and metadata exported by ml/training/train_crop_model.py.
"""

import json
import logging
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from app.core.config import get_settings
from app.services.knowledge_base import get_crop_guidance

logger = logging.getLogger("agrivision.ml.crop")


class CropRecommendationPredictor:
    def __init__(self) -> None:
        self.model = None
        self.metadata: dict[str, Any] = {}
        self.feature_names: list[str] = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
        self.loaded = False

    def load(self) -> bool:
        settings = get_settings()
        model_path = Path(settings.CROP_MODEL_PATH)
        meta_path = Path(settings.CROP_METADATA_PATH)

        if not model_path.exists():
            logger.warning("Crop recommendation model not found at %s. Train the model first.", model_path)
            self.loaded = False
            return False

        self.model = joblib.load(model_path)
        if meta_path.exists():
            with meta_path.open("r", encoding="utf-8") as f:
                self.metadata = json.load(f)
            self.feature_names = self.metadata.get("features", self.feature_names)

        self.loaded = True
        logger.info("Loaded CropRecommendationPredictor from %s", model_path)
        return True

    def predict(
        self,
        nitrogen: float,
        phosphorus: float,
        potassium: float,
        temperature: float,
        humidity: float,
        ph: float,
        rainfall: float,
    ) -> dict[str, Any]:
        if not self.loaded or self.model is None:
            if not self.load():
                raise RuntimeError(
                    "Crop recommendation model is not loaded. Run ml/training/train_crop_model.py first."
                )

        features_df = pd.DataFrame(
            [
                {
                    "N": nitrogen,
                    "P": phosphorus,
                    "K": potassium,
                    "temperature": temperature,
                    "humidity": humidity,
                    "ph": ph,
                    "rainfall": rainfall,
                }
            ]
        )[self.feature_names]

        probs = self.model.predict_proba(features_df)[0]
        classes = self.model.classes_
        top_indices = np.argsort(probs)[::-1][:3]

        top_crops = [
            {"crop": str(classes[idx]).title(), "confidence": round(float(probs[idx]), 4)}
            for idx in top_indices
        ]

        best_crop = top_crops[0]["crop"]
        best_conf = top_crops[0]["confidence"]
        guidance = get_crop_guidance(best_crop)

        return {
            "recommended_crop": best_crop,
            "confidence": best_conf,
            "top_crops": top_crops,
            "suitable_conditions": guidance["conditions"],
            "cultivation_guidance": guidance["guidance"],
        }


crop_predictor = CropRecommendationPredictor()
