"""Unit tests for dataset functions."""

import tempfile
from pathlib import Path
from PIL import Image
from plantcare.dataset import (
    CANONICAL_CLASSES,
    compute_file_sha256,
    compute_pixel_hash,
    extract_leaf_id,
    build_connected_groups,
)


def test_canonical_classes_count():
    assert len(CANONICAL_CLASSES) == 10
    assert "Tomato___healthy" in CANONICAL_CLASSES
    assert "Tomato___Bacterial_spot" in CANONICAL_CLASSES


def test_extract_leaf_id():
    fname1 = "00a203f4-a6b9-4700-9856-42526e952674___GCREC_Bact.Sp 3180.JPG"
    assert extract_leaf_id(fname1) == "00a203f4-a6b9-4700-9856-42526e952674"
    fname2 = "leaf123.jpg"
    assert extract_leaf_id(fname2) == "leaf123"


def test_file_and_pixel_hash():
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        img = Image.new("RGB", (64, 64), color=(255, 0, 0))
        img.save(tmp_path)

        sha = compute_file_sha256(tmp_path)
        px_hash = compute_pixel_hash(img)

        assert isinstance(sha, str) and len(sha) == 64
        assert isinstance(px_hash, str) and len(px_hash) == 64
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def test_build_connected_groups():
    records = [
        {"sample_id": 0, "sha256": "hash_a", "pixel_hash": "px_1", "leaf_id": "leaf_1"},
        {"sample_id": 1, "sha256": "hash_b", "pixel_hash": "px_1", "leaf_id": "leaf_2"},  # shares px_1 with 0
        {"sample_id": 2, "sha256": "hash_c", "pixel_hash": "px_2", "leaf_id": "leaf_3"},  # separate
    ]
    grouped, audit = build_connected_groups(records)
    assert grouped[0]["group_id"] == grouped[1]["group_id"]
    assert grouped[0]["group_id"] != grouped[2]["group_id"]
    assert audit["total_groups"] == 2
