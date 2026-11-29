"""Unit tests for group-aware split and zero-leakage assertions."""

import pytest
from plantcare.split import perform_group_split


def test_perform_group_split_zero_leakage():
    # Synthetic records with multiple samples sharing same group_id
    records = []
    sid = 0
    for class_id in range(10):
        for grp in range(15):
            gid = f"grp_c{class_id}_{grp}"
            for item in range(3):
                records.append({
                    "sample_id": sid,
                    "label_id": class_id,
                    "group_id": gid,
                    "leaf_id": f"leaf_{gid}",
                    "sha256": f"sha_{sid}",
                    "pixel_hash": f"px_{sid}",
                })
                sid += 1

    train, val, test, audit = perform_group_split(records, seed=42)

    assert audit["leakage_free"] is True
    assert audit["group_id_overlap"] == 0
    assert audit["sha256_overlap"] == 0
    assert audit["pixel_hash_overlap"] == 0
    assert audit["all_10_classes_present_all_splits"] is True
    assert len(train) + len(val) + len(test) == len(records)
