"""Inference and CLI prediction module for PlantCare-AI."""

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow import keras


class PlantCarePredictor:
    """Predictor for inference using exported release bundle."""

    def __init__(self, bundle_dir: str | Path):
        self.bundle_dir = Path(bundle_dir)
        self.model_path = self.bundle_dir / "model.keras"
        self.classes_path = self.bundle_dir / "class_names.json"

        if not self.model_path.exists():
            raise FileNotFoundError(f"Model file not found in bundle: {self.model_path}")
        if not self.classes_path.exists():
            raise FileNotFoundError(f"Classes file not found in bundle: {self.classes_path}")

        print(f"Loading release model from {self.model_path}...")
        self.model = keras.models.load_model(self.model_path, compile=False)

        with open(self.classes_path, "r", encoding="utf-8") as f:
            classes_data = json.load(f)

        if isinstance(classes_data, dict) and "classes" in classes_data:
            self.classes = classes_data["classes"]
            self.class_names = [c.get("source_folder", f"Class_{c.get('id', i)}") for i, c in enumerate(self.classes)]
            self.display_names = [c.get("display_id", self.class_names[i]) for i, c in enumerate(self.classes)]
        elif isinstance(classes_data, dict):
            self.class_names = list(classes_data.keys())
            self.display_names = list(classes_data.values())
        else:
            self.class_names = [str(x) for x in classes_data]
            self.display_names = self.class_names

    def predict_image(self, image_path: str | Path, top_k: int = 3) -> Dict[str, Any]:
        p = Path(image_path)
        if not p.exists():
            raise FileNotFoundError(f"Image not found: {p}")

        # Size check (max 10MB)
        if p.stat().st_size > 10 * 1024 * 1024:
            raise ValueError(f"Image file exceeds 10MB limit: {p.stat().st_size} bytes")

        # Verify and load image
        try:
            with Image.open(p) as img_check:
                img_check.verify()
            with Image.open(p) as img:
                img = img.convert("RGB")
                img = img.resize((260, 260), Image.BILINEAR)
                arr = np.array(img, dtype=np.float32)
        except Exception as e:
            raise ValueError(f"Corrupt or unsupported image file: {e}")

        # Input contract: shape (1, 260, 260, 3), float32 in [0, 255]
        tensor = np.expand_dims(arr, axis=0)

        t0 = time.perf_counter()
        preds = self.model(tensor, training=False).numpy()[0]
        latency_ms = (time.perf_counter() - t0) * 1000.0

        top_indices = np.argsort(preds)[::-1][:top_k]
        top_list = []
        for rank, idx in enumerate(top_indices):
            top_list.append({
                "rank": rank + 1,
                "class_id": int(idx),
                "label": self.class_names[idx],
                "display_name": self.display_names[idx],
                "confidence": round(float(preds[idx]), 4),
            })

        top1 = top_list[0]
        return {
            "image": p.name,
            "predicted_class_id": top1["class_id"],
            "predicted_label": top1["label"],
            "display_name": top1["display_name"],
            "confidence": top1["confidence"],
            "top_k": top_list,
            "inference_ms": round(latency_ms, 2),
            "disclaimer": "Prediksi closed-set, bukan diagnosis pasti."
        }
