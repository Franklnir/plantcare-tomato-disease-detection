"""Dataset acquisition, validation, EDA and deduplication for PlantVillage Tomato."""

import csv
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from PIL import Image
import numpy as np


CANONICAL_CLASSES = [
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
]

LABEL_TO_ID = {name: i for i, name in enumerate(CANONICAL_CLASSES)}


def compute_file_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def compute_pixel_hash(img: Image.Image) -> str:
    arr = np.array(img.convert("RGB"))
    return hashlib.sha256(arr.tobytes()).hexdigest()


def extract_leaf_id(filename: str) -> str:
    """Extract leaf identifier if available in PlantVillage naming scheme."""
    stem = Path(filename).stem
    # Standard PlantVillage pattern: e.g. '00a203f4-a6b9-4700-9856-42526e952674___GCREC_Bact.Sp 3180.JPG'
    # or 'GCREC_Bact.Sp 3180'
    if "___" in stem:
        parts = stem.split("___")
        return parts[0].strip()
    return stem


def scan_raw_dataset(raw_dir: Path, root_dir: Path) -> List[Dict[str, Any]]:
    """Scan raw directory for the 10 canonical Tomato classes."""
    records = []
    sample_id = 0

    for label_name in CANONICAL_CLASSES:
        class_dir = raw_dir / label_name
        if not class_dir.exists():
            # Check for alternative directory naming or spaces
            alt_dirs = [d for d in raw_dir.iterdir() if d.is_dir() and d.name.lower().replace(" ", "_") == label_name.lower().replace(" ", "_")]
            if alt_dirs:
                class_dir = alt_dirs[0]
            else:
                continue

        label_id = LABEL_TO_ID[label_name]
        for img_path in sorted(class_dir.iterdir()):
            if img_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
                continue

            try:
                with Image.open(img_path) as im:
                    w, h = im.size
                    im_format = im.format
                    pixel_h = compute_pixel_hash(im)
            except Exception as e:
                # Corrupt image
                continue

            file_sha = compute_file_sha256(img_path)
            leaf_id = extract_leaf_id(img_path.name)
            rel_path = img_path.relative_to(root_dir).as_posix()

            records.append({
                "sample_id": sample_id,
                "relative_path": rel_path,
                "label_name": label_name,
                "label_id": label_id,
                "leaf_id": leaf_id,
                "group_id": leaf_id,  # Will be refined by connected components
                "sha256": file_sha,
                "pixel_hash": pixel_h,
                "official_split": "train",  # Default or preserved
                "split": "train",
                "width": w,
                "height": h,
            })
            sample_id += 1

    return records


def build_connected_groups(records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Group samples by shared leaf_id, sha256, and pixel_hash using union-find."""
    parent = {}

    def find(i):
        if parent[i] == i:
            return i
        parent[i] = find(parent[i])
        return parent[i]

    def union(i, j):
        root_i = find(i)
        root_j = find(j)
        if root_i != root_j:
            parent[root_i] = root_j

    for r in records:
        sid = r["sample_id"]
        parent[sid] = sid

    # Hash maps for linking
    sha_map: Dict[str, int] = {}
    pixel_map: Dict[str, int] = {}
    leaf_map: Dict[str, int] = {}

    duplicate_pairs = []

    for r in records:
        sid = r["sample_id"]
        sha = r["sha256"]
        px = r["pixel_hash"]
        leaf = r["leaf_id"]

        if sha in sha_map:
            union(sid, sha_map[sha])
            duplicate_pairs.append({"type": "exact_sha", "id1": sid, "id2": sha_map[sha]})
        else:
            sha_map[sha] = sid

        if px in pixel_map:
            union(sid, pixel_map[px])
            if px not in sha_map:
                duplicate_pairs.append({"type": "pixel_hash", "id1": sid, "id2": pixel_map[px]})
        else:
            pixel_map[px] = sid

        if leaf:
            if leaf in leaf_map:
                union(sid, leaf_map[leaf])
            else:
                leaf_map[leaf] = sid

    # Assign canonical group_id
    group_map = {}
    gid_counter = 0
    for r in records:
        root_id = find(r["sample_id"])
        if root_id not in group_map:
            group_map[root_id] = f"grp_{gid_counter:06d}"
            gid_counter += 1
        r["group_id"] = group_map[root_id]

    audit_info = {
        "total_records": len(records),
        "total_groups": gid_counter,
        "duplicate_pairs_count": len(duplicate_pairs),
        "duplicate_pairs": duplicate_pairs[:100],  # sample
    }
    return records, audit_info


def save_manifest(records: List[Dict[str, Any]], out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "sample_id", "relative_path", "label_name", "label_id",
        "leaf_id", "group_id", "sha256", "official_split", "split", "width", "height"
    ]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for r in sorted(records, key=lambda x: x["sample_id"]):
            writer.writerow(r)
