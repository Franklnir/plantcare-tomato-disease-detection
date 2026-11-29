"""Evaluation, testing metrics, confusion matrix, error analysis and latency profiling."""

import csv
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)
import tensorflow as tf
from tensorflow import keras


def evaluate_model_on_test(
    model: keras.Model,
    test_ds: tf.data.Dataset,
    test_records: List[Dict[str, Any]],
    class_names: List[str],
    out_dir: Path,
    model_name: str,
) -> Dict[str, Any]:
    """Run deterministic test evaluation, compute all required metrics, CM, error analysis and latency."""
    out_dir.mkdir(parents=True, exist_ok=True)
    labels = list(range(len(class_names)))

    # Step 1: Predictions
    print(f"\nEvaluating {model_name} on locked test set ({len(test_records)} samples)...")
    raw_preds = model.predict(test_ds, verbose=1)
    y_pred = np.argmax(raw_preds, axis=1)
    y_true = np.array([int(r["label_id"]) for r in test_records])

    assert len(y_pred) == len(y_true), f"Mismatch in predictions count {len(y_pred)} vs ground truth {len(y_true)}"

    # Step 2: Global Metrics
    acc = float(accuracy_score(y_true, y_pred))
    p_macro, r_macro, f1_macro, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average="macro", zero_division=0
    )
    p_weight, r_weight, f1_weight, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average="weighted", zero_division=0
    )

    # Step 3: Confusion Matrix
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    assert cm.sum() == len(y_true), f"CM sum {cm.sum()} != N {len(y_true)}"

    with np.errstate(divide="ignore", invalid="ignore"):
        cm_norm = np.nan_to_num(cm.astype("float") / cm.sum(axis=1)[:, np.newaxis])

    # Step 4: Per-class metrics
    p_class, r_class, f1_class, support_class = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average=None, zero_division=0
    )

    per_class_rows = []
    for i, cname in enumerate(class_names):
        per_class_rows.append({
            "class_id": i,
            "class_name": cname,
            "precision": round(float(p_class[i]), 4),
            "recall": round(float(r_class[i]), 4),
            "f1_score": round(float(f1_class[i]), 4),
            "support": int(support_class[i]),
        })

    # Save per_class.csv
    per_class_csv = out_dir / f"{model_name}_per_class.csv"
    with open(per_class_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["class_id", "class_name", "precision", "recall", "f1_score", "support"])
        writer.writeheader()
        writer.writerows(per_class_rows)

    # Step 5: Save predictions.csv
    preds_csv = out_dir / f"{model_name}_predictions.csv"
    with open(preds_csv, "w", newline="", encoding="utf-8") as f:
        fieldnames = ["sample_id", "relative_path", "true_id", "true_label", "pred_id", "pred_label", "confidence", "is_correct"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for idx, r in enumerate(test_records):
            conf = float(raw_preds[idx][y_pred[idx]])
            writer.writerow({
                "sample_id": r["sample_id"],
                "relative_path": r["relative_path"],
                "true_id": y_true[idx],
                "true_label": class_names[y_true[idx]],
                "pred_id": int(y_pred[idx]),
                "pred_label": class_names[y_pred[idx]],
                "confidence": round(conf, 4),
                "is_correct": int(y_true[idx] == y_pred[idx]),
            })

    # Step 6: Error Analysis
    errors = []
    for idx, r in enumerate(test_records):
        if y_true[idx] != y_pred[idx]:
            errors.append({
                "sample_id": r["sample_id"],
                "true_class": class_names[y_true[idx]],
                "pred_class": class_names[y_pred[idx]],
                "confidence": round(float(raw_preds[idx][y_pred[idx]]), 4),
            })

    # Top misclassified pairs
    misclass_pairs: Dict[str, int] = {}
    for e in errors:
        pair_key = f"{e['true_class']} -> {e['pred_class']}"
        misclass_pairs[pair_key] = misclass_pairs.get(pair_key, 0) + 1
    top_errors = sorted(misclass_pairs.items(), key=lambda x: x[1], reverse=True)[:10]

    # Step 7: Latency Profiling (Batch 1, preloaded tensor)
    dummy_input = tf.zeros((1, 260, 260, 3), dtype=tf.float32)
    # Warm-up (10 runs)
    for _ in range(10):
        _ = model(dummy_input, training=False).numpy()

    # Timed runs (50 runs)
    timings = []
    for _ in range(50):
        t0 = time.perf_counter()
        _ = model(dummy_input, training=False).numpy()
        timings.append((time.perf_counter() - t0) * 1000.0)  # ms

    median_latency_ms = round(float(np.median(timings)), 2)
    p95_latency_ms = round(float(np.percentile(timings, 95)), 2)

    total_params = int(model.count_params())
    trainable_params = int(sum(np.prod(p.shape) for p in model.trainable_weights))

    metrics = {
        "model_name": model_name,
        "test_samples": len(test_records),
        "accuracy": round(acc, 4),
        "macro_precision": round(float(p_macro), 4),
        "macro_recall": round(float(r_macro), 4),
        "macro_f1": round(float(f1_macro), 4),
        "weighted_f1": round(float(f1_weight), 4),
        "total_params": total_params,
        "trainable_params": trainable_params,
        "median_latency_ms": median_latency_ms,
        "p95_latency_ms": p95_latency_ms,
        "total_errors": len(errors),
        "top_misclassifications": [{"pair": p, "count": c} for p, c in top_errors],
        "confusion_matrix": cm.tolist(),
        "confusion_matrix_normalized": cm_norm.tolist(),
    }

    metrics_json = out_dir / f"{model_name}_metrics.json"
    with open(metrics_json, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    return metrics
