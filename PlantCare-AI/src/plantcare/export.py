"""Export model bundle, metadata generation and reload parity verification."""

import hashlib
import json
import shutil
from pathlib import Path
from typing import Any, Dict
import numpy as np
import tensorflow as tf
from tensorflow import keras


def compute_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def export_bundle(
    source_model_path: Path,
    selection_info: Dict[str, Any],
    class_names_path: Path,
    out_dir: Path,
    test_metrics: Dict[str, Any],
) -> Dict[str, Any]:
    """Package release model bundle into target directory."""
    out_dir.mkdir(parents=True, exist_ok=True)
    target_model_path = out_dir / "model.keras"

    # Copy model
    shutil.copy2(source_model_path, target_model_path)
    model_sha = compute_sha256(target_model_path)
    model_size_bytes = target_model_path.stat().st_size

    # Copy class names
    target_classes_path = out_dir / "class_names.json"
    shutil.copy2(class_names_path, target_classes_path)

    # Generate metadata
    metadata = {
        "model_name": selection_info.get("selected_model", "efficientnetv2b2"),
        "run_id": selection_info.get("run_id", "final_run"),
        "architecture": selection_info.get("selected_model", "efficientnetv2b2"),
        "model_file": target_model_path.name,
        "model_sha256": model_sha,
        "model_file_size_bytes": model_size_bytes,
        "input_contract": {
            "image_size": [260, 260],
            "channels": 3,
            "dtype": "float32",
            "range": [0.0, 255.0],
            "color_space": "RGB"
        },
        "output_contract": {
            "num_classes": 10,
            "activation": "softmax",
            "interpretation": "Closed-set probability distribution over 10 tomato leaf classes"
        },
        "validation_selection": {
            "metric": selection_info.get("selection_metric", "val_macro_f1"),
            "val_macro_f1": selection_info.get("val_macro_f1"),
            "val_loss": selection_info.get("val_loss"),
            "status": "locked"
        },
        "test_performance": {
            "accuracy": test_metrics.get("accuracy"),
            "macro_f1": test_metrics.get("macro_f1"),
            "weighted_f1": test_metrics.get("weighted_f1"),
            "median_latency_ms": test_metrics.get("median_latency_ms"),
            "p95_latency_ms": test_metrics.get("p95_latency_ms"),
        },
        "disclaimer": "Eksperimen akademik TIF701 Kelompok 1. Prediksi closed-set, bukan diagnosis penyakit definitif di lapangan."
    }

    meta_path = out_dir / "metadata.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    # Model card
    model_card = f"""# Model Card: PlantCare-AI Tomato Leaf Disease Classifier

## Model Overview
- **Arsitektur:** {metadata['architecture']}
- **Ukuran File:** {model_size_bytes / (1024*1024):.2f} MB ({model_size_bytes} bytes)
- **Input:** 260x260x3 RGB float32 [0, 255]
- **Output:** Softmax 10 kelas daun tomat
- **Akurasi Testing:** {test_metrics.get('accuracy', 0.0) * 100:.2f}%
- **Macro-F1 Testing:** {test_metrics.get('macro_f1', 0.0):.4f}

## Batasan dan Etika
Model ini dilatih pada dataset PlantVillage dengan kondisi pemotretan terkontrol. Prediksi bersifat closed-set dan tidak menjamin generalisasi di lapangan kebun terbuka dengan pencahayaan kompleks.
"""
    with open(out_dir / "model_card.md", "w", encoding="utf-8") as f:
        f.write(model_card)

    # Checksums
    checksums = {}
    for f in [target_model_path, target_classes_path, meta_path]:
        checksums[f.name] = compute_sha256(f)

    with open(out_dir / "checksums.sha256", "w", encoding="utf-8") as f:
        for fname, h in checksums.items():
            f.write(f"{h}  {fname}\n")

    return metadata


def verify_reload_parity(
    original_model: keras.Model,
    exported_model_path: Path,
    test_batch: np.ndarray,
    atol: float = 1e-4,
) -> Dict[str, Any]:
    """Assert reload parity between in-memory model and reloaded bundle."""
    reloaded_model = keras.models.load_model(exported_model_path, compile=False)

    preds_orig = original_model(test_batch, training=False).numpy()
    preds_reload = reloaded_model(test_batch, training=False).numpy()

    max_diff = float(np.max(np.abs(preds_orig - preds_reload)))
    argmax_orig = np.argmax(preds_orig, axis=1)
    argmax_reload = np.argmax(preds_reload, axis=1)
    class_match = bool(np.array_equal(argmax_orig, argmax_reload))

    is_parity = (max_diff <= atol) and class_match
    return {
        "status": "PASS" if is_parity else "FAIL",
        "max_abs_diff": max_diff,
        "tolerance": atol,
        "class_match": class_match,
        "tested_samples": len(test_batch),
    }
