"""Leakage-free group split module for PlantCare-AI."""

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold


def perform_group_split(
    records: List[Dict[str, Any]],
    val_fraction: float = 0.20,
    test_fraction: float = 0.20,
    seed: int = 42,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
    """Perform deterministic, stratified, group-aware 3-way split (train/val/test)."""
    # Unique groups
    groups = np.array([r["group_id"] for r in records])
    labels = np.array([r["label_id"] for r in records])
    indices = np.arange(len(records))

    # Step 1: Stratified Group split for Test (~20%)
    # Using 5-fold StratifiedGroupKFold, fold 0 is test (20%)
    sgkf_test = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)
    train_val_idx, test_idx = next(sgkf_test.split(indices, labels, groups))

    # Step 2: Split remaining train_val into train and val (~80:20 of train_val => ~64:16 of total)
    tv_indices = indices[train_val_idx]
    tv_labels = labels[train_val_idx]
    tv_groups = groups[train_val_idx]

    sgkf_val = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed + 1)
    train_sub_idx, val_sub_idx = next(sgkf_val.split(tv_indices, tv_labels, tv_groups))

    final_train_idx = set(tv_indices[train_sub_idx])
    final_val_idx = set(tv_indices[val_sub_idx])
    final_test_idx = set(indices[test_idx])

    train_records = []
    val_records = []
    test_records = []

    for r in records:
        sid = r["sample_id"]
        if sid in final_train_idx:
            r["split"] = "train"
            train_records.append(r)
        elif sid in final_val_idx:
            r["split"] = "val"
            val_records.append(r)
        elif sid in final_test_idx:
            r["split"] = "test"
            test_records.append(r)

    # Audit assertions
    train_groups = set(r["group_id"] for r in train_records)
    val_groups = set(r["group_id"] for r in val_records)
    test_groups = set(r["group_id"] for r in test_records)

    train_sha = set(r["sha256"] for r in train_records)
    val_sha = set(r["sha256"] for r in val_records)
    test_sha = set(r["sha256"] for r in test_records)

    train_px = set(r["pixel_hash"] for r in train_records)
    val_px = set(r["pixel_hash"] for r in val_records)
    test_px = set(r["pixel_hash"] for r in test_records)

    train_classes = set(r["label_id"] for r in train_records)
    val_classes = set(r["label_id"] for r in val_records)
    test_classes = set(r["label_id"] for r in test_records)

    group_overlap = len(train_groups & val_groups) + len(train_groups & test_groups) + len(val_groups & test_groups)
    sha_overlap = len(train_sha & val_sha) + len(train_sha & test_sha) + len(val_sha & test_sha)
    px_overlap = len(train_px & val_px) + len(train_px & test_px) + len(val_px & test_px)

    audit = {
        "seed": seed,
        "total_records": len(records),
        "train_count": len(train_records),
        "val_count": len(val_records),
        "test_count": len(test_records),
        "train_pct": round(len(train_records) / len(records) * 100, 2),
        "val_pct": round(len(val_records) / len(records) * 100, 2),
        "test_pct": round(len(test_records) / len(records) * 100, 2),
        "train_classes_count": len(train_classes),
        "val_classes_count": len(val_classes),
        "test_classes_count": len(test_classes),
        "all_10_classes_present_all_splits": bool(len(train_classes) == 10 and len(val_classes) == 10 and len(test_classes) == 10),
        "group_id_overlap": group_overlap,
        "sha256_overlap": sha_overlap,
        "pixel_hash_overlap": px_overlap,
        "leakage_free": bool(group_overlap == 0 and sha_overlap == 0 and px_overlap == 0),
    }

    if not audit["leakage_free"]:
        raise ValueError(f"CRITICAL: Data leakage detected in split! Audit: {audit}")
    if not audit["all_10_classes_present_all_splits"]:
        raise ValueError(f"CRITICAL: Missing classes in splits! Audit: {audit}")

    return train_records, val_records, test_records, audit


def audit_split_files(manifests_dir: Path) -> Dict[str, Any]:
    """Read saved manifest CSVs and assert 0 leakage and full integrity."""
    splits = {}
    for s in ["train", "val", "test"]:
        p = manifests_dir / f"{s}.csv"
        if not p.exists():
            raise FileNotFoundError(f"Manifest not found: {p}")
        with open(p, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            splits[s] = list(reader)

    groups = {s: set(r["group_id"] for r in splits[s]) for s in splits}
    shas = {s: set(r["sha256"] for r in splits[s]) for s in splits}
    pixels = {s: set(r["pixel_hash"] for r in splits[s]) for s in splits}
    classes = {s: set(int(r["label_id"]) for r in splits[s]) for s in splits}

    leakage_groups = (groups["train"] & groups["val"]) | (groups["train"] & groups["test"]) | (groups["val"] & groups["test"])
    leakage_sha = (shas["train"] & shas["val"]) | (shas["train"] & shas["test"]) | (shas["val"] & shas["test"])
    leakage_px = (pixels["train"] & pixels["val"]) | (pixels["train"] & pixels["test"]) | (pixels["val"] & pixels["test"])

    res = {
        "train_samples": len(splits["train"]),
        "val_samples": len(splits["val"]),
        "test_samples": len(splits["test"]),
        "group_leakage_count": len(leakage_groups),
        "sha_leakage_count": len(leakage_sha),
        "pixel_leakage_count": len(leakage_px),
        "classes_in_train": sorted(list(classes["train"])),
        "classes_in_val": sorted(list(classes["val"])),
        "classes_in_test": sorted(list(classes["test"])),
        "status": "PASS" if (len(leakage_groups) == 0 and len(leakage_sha) == 0 and len(leakage_px) == 0 and len(classes["train"]) == 10 and len(classes["val"]) == 10 and len(classes["test"]) == 10) else "FAIL"
    }
    return res
