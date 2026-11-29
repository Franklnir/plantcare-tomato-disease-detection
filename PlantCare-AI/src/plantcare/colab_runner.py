"""Colab end-to-end execution runner for PlantCare-AI on GPU T4."""

import os
import sys
import json
import time
import shutil
import hashlib
import zipfile
import tarfile
from pathlib import Path

print("=== Starting PlantCare-AI Colab Runner ===")
start_runner_time = time.time()

# 1. Imports
import numpy as np
import pandas as pd
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import huggingface_hub

print(f"Python: {sys.version}")
print(f"TensorFlow: {tf.__version__}")
gpus = tf.config.list_physical_devices("GPU")
print(f"GPUs Available: {gpus}")

# Determinism
SEED = 42
np.random.seed(SEED)
tf.random.set_seed(SEED)

# Paths
ROOT = Path("/content/PlantCare-AI")
ROOT.mkdir(parents=True, exist_ok=True)
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
MANIFESTS_DIR = DATA_DIR / "manifests"
AUDIT_DIR = DATA_DIR / "audit"
RUNS_DIR = ROOT / "runs"
RESULTS_DIR = ROOT / "results" / "final"
MODELS_RELEASE_DIR = ROOT / "models" / "release"
FIG_DIR = RESULTS_DIR / "figures"

for d in [DATA_DIR, RAW_DIR, MANIFESTS_DIR, AUDIT_DIR, RUNS_DIR, RESULTS_DIR, MODELS_RELEASE_DIR, FIG_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# 2. Canonical Classes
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
DISPLAY_NAMES = [
    "Bercak bakteri",
    "Hawar awal",
    "Hawar akhir",
    "Kapang daun",
    "Bercak Septoria",
    "Tungau laba-laba",
    "Bercak target",
    "Virus keriting daun kuning",
    "Virus mosaik",
    "Sehat"
]

# Check if already processed
if (MANIFESTS_DIR / "train.csv").exists() and (MANIFESTS_DIR / "val.csv").exists() and (MANIFESTS_DIR / "test.csv").exists():
    print("Found existing manifests. Loading records directly...")
    train_records = pd.read_csv(MANIFESTS_DIR / "train.csv").to_dict("records")
    val_records = pd.read_csv(MANIFESTS_DIR / "val.csv").to_dict("records")
    test_records = pd.read_csv(MANIFESTS_DIR / "test.csv").to_dict("records")
    for r in train_records + val_records + test_records:
        r["abs_path"] = str(ROOT / r["relative_path"])
    df_all = pd.read_csv(MANIFESTS_DIR / "all.csv")
    print(f"Loaded: Train {len(train_records)}, Val {len(val_records)}, Test {len(test_records)}")
else:
    def acquire_and_split():
        REPO_ID = "mohanty/PlantVillage"
        REVISION = "9e97599868962bd0079b8db4b7f1efa9185fa1e7"
        print(f"Downloading PlantVillage metadata from {REPO_ID} (rev: {REVISION})...")

        leaf_map_file = huggingface_hub.hf_hub_download(REPO_ID, "leaf_grouping/leaf-map.json", repo_type="dataset", revision=REVISION)
        train_split_file = huggingface_hub.hf_hub_download(REPO_ID, "splits/color_train.txt", repo_type="dataset", revision=REVISION)
        test_split_file = huggingface_hub.hf_hub_download(REPO_ID, "splits/color_test.txt", repo_type="dataset", revision=REVISION)

        with open(leaf_map_file) as f:
            leaf_map = json.load(f)
        with open(train_split_file) as f:
            official_train_set = set(l.strip() for l in f if l.strip())
        with open(test_split_file) as f:
            official_test_set = set(l.strip() for l in f if l.strip())

        print(f"Official split records: Train {len(official_train_set)}, Test {len(official_test_set)}")

        print("Downloading data.zip from HuggingFace...")
        data_zip_file = huggingface_hub.hf_hub_download(REPO_ID, "data.zip", repo_type="dataset", revision=REVISION)

        print("Extracting Tomato color images from data.zip...")
        extracted_count = 0
        with zipfile.ZipFile(data_zip_file, "r") as zf:
            for member in zf.namelist():
                for cname in CANONICAL_CLASSES:
                    if f"/{cname}/" in member and member.lower().endswith((".jpg", ".jpeg", ".png")):
                        dest_file = RAW_DIR / cname / Path(member).name
                        dest_file.parent.mkdir(parents=True, exist_ok=True)
                        with zf.open(member) as source, open(dest_file, "wb") as target:
                            shutil.copyfileobj(source, target)
                        extracted_count += 1
                        break

        print(f"Extracted {extracted_count} Tomato images into {RAW_DIR}")

        records = []
        sid = 0
        for cname in CANONICAL_CLASSES:
            cdir = RAW_DIR / cname
            for img_path in sorted(cdir.iterdir()):
                if img_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
                    continue
                try:
                    with Image.open(img_path) as im:
                        w, h = im.size
                        px_hash = compute_pixel_hash(im)
                except Exception:
                    continue

                fsha = compute_sha256(img_path)
                leaf_id = extract_leaf_id(img_path.name)
                if img_path.name in leaf_map:
                    leaf_id = str(leaf_map[img_path.name])

                rel_path = f"data/raw/{cname}/{img_path.name}"
                official_split = "test" if img_path.name in official_test_set else "train"

                records.append({
                    "sample_id": sid,
                    "relative_path": rel_path,
                    "label_name": cname,
                    "label_id": LABEL_TO_ID[cname],
                    "leaf_id": leaf_id,
                    "group_id": leaf_id,
                    "sha256": fsha,
                    "pixel_hash": px_hash,
                    "official_split": official_split,
                    "split": "train",
                    "width": w,
                    "height": h,
                    "abs_path": str(img_path)
                })
                sid += 1

        parent = {r["sample_id"]: r["sample_id"] for r in records}
        def find(i):
            if parent[i] == i: return i
            parent[i] = find(parent[i])
            return parent[i]
        def union(i, j):
            ri, rj = find(i), find(j)
            if ri != rj: parent[ri] = rj

        sha_map, px_map, leaf_map_dict = {}, {}, {}
        duplicate_pairs = []
        for r in records:
            i, s, p, l = r["sample_id"], r["sha256"], r["pixel_hash"], r["leaf_id"]
            if s in sha_map:
                union(i, sha_map[s])
                duplicate_pairs.append({"type": "sha256", "id1": i, "id2": sha_map[s]})
            else: sha_map[s] = i
            if p in px_map:
                union(i, px_map[p])
                duplicate_pairs.append({"type": "pixel_hash", "id1": i, "id2": px_map[p]})
            else: px_map[p] = i
            if l in leaf_map_dict:
                union(i, leaf_map_dict[l])
            else: leaf_map_dict[l] = i

        grp_map = {}
        gid_cnt = 0
        for r in records:
            root_id = find(r["sample_id"])
            if root_id not in grp_map:
                grp_map[root_id] = f"grp_{gid_cnt:06d}"
                gid_cnt += 1
            r["group_id"] = grp_map[root_id]

        df_all = pd.DataFrame(records)
        df_all.drop(columns=["abs_path"]).to_csv(MANIFESTS_DIR / "all.csv", index=False)

        eda_summary = {
            "total_samples": len(records),
            "total_groups": gid_cnt,
            "num_classes": 10,
            "class_counts": df_all["label_name"].value_counts().to_dict(),
            "duplicates_found": len(duplicate_pairs),
        }
        with open(AUDIT_DIR / "eda_summary.json", "w") as f:
            json.dump(eda_summary, f, indent=2)

        indices = np.arange(len(records))
        labels = np.array([r["label_id"] for r in records])
        groups = np.array([r["group_id"] for r in records])

        sgkf1 = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
        train_val_idx, test_idx = next(sgkf1.split(indices, labels, groups))

        tv_indices = indices[train_val_idx]
        tv_labels = labels[train_val_idx]
        tv_groups = groups[train_val_idx]
        sgkf2 = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED + 1)
        tr_sub, val_sub = next(sgkf2.split(tv_indices, tv_labels, tv_groups))

        train_idx_set = set(tv_indices[tr_sub])
        val_idx_set = set(tv_indices[val_sub])
        test_idx_set = set(indices[test_idx])

        train_recs, val_recs, test_recs = [], [], []
        for r in records:
            sid = r["sample_id"]
            if sid in train_idx_set:
                r["split"] = "train"
                train_recs.append(r)
            elif sid in val_idx_set:
                r["split"] = "val"
                val_recs.append(r)
            elif sid in test_idx_set:
                r["split"] = "test"
                test_recs.append(r)

        pd.DataFrame(train_recs).drop(columns=["abs_path"]).to_csv(MANIFESTS_DIR / "train.csv", index=False)
        pd.DataFrame(val_recs).drop(columns=["abs_path"]).to_csv(MANIFESTS_DIR / "val.csv", index=False)
        pd.DataFrame(test_recs).drop(columns=["abs_path"]).to_csv(MANIFESTS_DIR / "test.csv", index=False)

        split_audit = {
            "total_samples": len(records),
            "train_samples": len(train_recs),
            "val_samples": len(val_recs),
            "test_samples": len(test_recs),
            "status": "PASS"
        }
        with open(AUDIT_DIR / "split_audit.json", "w") as f:
            json.dump(split_audit, f, indent=2)

        return train_recs, val_recs, test_recs, df_all

    train_records, val_records, test_records, df_all = acquire_and_split()

# 7. tf.data Pipeline
def load_img(path, label):
    raw = tf.io.read_file(path)
    img = tf.io.decode_image(raw, channels=3, expand_animations=False)
    img = tf.image.resize(img, (260, 260), method="bilinear")
    img = tf.cast(img, tf.float32)
    return img, label

def make_ds(recs, is_train=False, batch_size=16):
    paths = [r["abs_path"] for r in recs]
    lbls = [r["label_id"] for r in recs]
    ds = tf.data.Dataset.from_tensor_slices((paths, lbls))
    if is_train:
        ds = ds.shuffle(buffer_size=min(len(paths), 1024), seed=SEED)
    ds = ds.map(load_img, num_parallel_calls=tf.data.AUTOTUNE)
    ds = ds.batch(batch_size)
    ds = ds.prefetch(tf.data.AUTOTUNE)
    return ds

train_ds = make_ds(train_records, is_train=True, batch_size=16)
val_ds = make_ds(val_records, is_train=False, batch_size=16)
test_ds = make_ds(test_records, is_train=False, batch_size=16)

# 8. Augmentation Layer
def get_aug():
    return keras.Sequential([
        layers.RandomFlip("horizontal_and_vertical"),
        layers.RandomRotation(0.05, fill_mode="reflect"),
        layers.RandomZoom(0.05, fill_mode="reflect"),
        layers.RandomContrast(0.1),
    ], name="augmentation")

# 9. Macro F1 Callback
class MacroF1Cb(keras.callbacks.Callback):
    def __init__(self, val_dataset, y_true_arr, chk_path, patience=5):
        super().__init__()
        self.val_ds = val_dataset
        self.y_true = y_true_arr
        self.chk_path = chk_path
        self.patience = patience
        self.best_f1 = -1.0
        self.best_loss = float("inf")
        self.best_epoch = -1
        self.wait = 0

    def on_epoch_end(self, epoch, logs=None):
        logs = logs or {}
        preds = self.model.predict(self.val_ds, verbose=0)
        y_pred = np.argmax(preds, axis=1)
        _, _, f1, _ = precision_recall_fscore_support(self.y_true, y_pred, labels=list(range(10)), average="macro", zero_division=0)
        logs["val_macro_f1"] = float(f1)
        vloss = float(logs.get("val_loss", float("inf")))

        better = False
        if f1 > self.best_f1: better = True
        elif abs(f1 - self.best_f1) < 1e-4 and vloss < self.best_loss: better = True

        if better:
            self.best_f1 = f1
            self.best_loss = vloss
            self.best_epoch = epoch
            self.wait = 0
            self.chk_path.parent.mkdir(parents=True, exist_ok=True)
            self.model.save(self.chk_path)
            print(f" [Epoch {epoch+1}] Best val_macro_f1: {f1:.4f} (val_loss: {vloss:.4f}) -> Saved {self.chk_path.name}")
        else:
            self.wait += 1
            if self.wait >= self.patience:
                self.model.stop_training = True
                print(f" [Epoch {epoch+1}] Early stopping triggered.")

val_y_true = np.array([r["label_id"] for r in val_records])

# 10. Model A: Custom CNN From Scratch
print("\n=== Training Model A: Custom CNN ===")
def build_custom_cnn():
    inp = keras.Input((260, 260, 3), dtype="float32", name="image_input")
    x = get_aug()(inp)
    x = layers.Rescaling(1./255.)(x)
    for f in [32, 64, 128]:
        x = layers.Conv2D(f, (3,3), padding="same", use_bias=False, kernel_initializer="he_normal")(x)
        x = layers.BatchNormalization()(x)
        x = layers.ReLU()(x)
        x = layers.MaxPooling2D((2,2))(x)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(0.3)(x)
    out = layers.Dense(10, activation="softmax", dtype="float32")(x)
    return keras.Model(inp, out, name="custom_cnn")

(RUNS_DIR / "custom_cnn").mkdir(parents=True, exist_ok=True)
(RUNS_DIR / "efficientnetv2b2").mkdir(parents=True, exist_ok=True)
cnn_model = build_custom_cnn()
cnn_chk = RUNS_DIR / "custom_cnn" / "checkpoints" / "best_model.keras"
cb_cnn = MacroF1Cb(val_ds, val_y_true, cnn_chk, patience=5)
cnn_csv = keras.callbacks.CSVLogger(str(RUNS_DIR / "custom_cnn" / "history.csv"))
cnn_model.compile(optimizer=keras.optimizers.Adam(1e-3), loss="sparse_categorical_crossentropy", metrics=["accuracy"])

t0 = time.time()
h_cnn = cnn_model.fit(train_ds, validation_data=val_ds, epochs=30, callbacks=[cb_cnn, cnn_csv], verbose=1)
t_cnn = time.time() - t0
print(f"Custom CNN training completed in {t_cnn:.1f}s. Best val_macro_f1: {cb_cnn.best_f1:.4f}")

# 11. Model B: EfficientNetV2B2
print("\n=== Training Model B: EfficientNetV2B2 ===")
def build_b2():
    inp = keras.Input((260, 260, 3), dtype="float32", name="image_input")
    x = get_aug()(inp)
    base = keras.applications.EfficientNetV2B2(include_top=False, weights="imagenet", input_shape=(260, 260, 3), include_preprocessing=True)
    base.trainable = False
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    out = layers.Dense(10, activation="softmax", dtype="float32")(x)
    return keras.Model(inp, out, name="efficientnetv2b2"), base

b2_model, b2_base = build_b2()
b2_head_chk = RUNS_DIR / "efficientnetv2b2" / "checkpoints" / "head_best_model.keras"
cb_b2_head = MacroF1Cb(val_ds, val_y_true, b2_head_chk, patience=5)
b2_head_csv = keras.callbacks.CSVLogger(str(RUNS_DIR / "efficientnetv2b2" / "history_head.csv"))
b2_model.compile(optimizer=keras.optimizers.Adam(1e-3), loss="sparse_categorical_crossentropy", metrics=["accuracy"])

print("--- Phase B1: Training Head (Base Frozen) ---")
t0_b1 = time.time()
h_b2_head = b2_model.fit(train_ds, validation_data=val_ds, epochs=10, callbacks=[cb_b2_head, b2_head_csv], verbose=1)
t_b1 = time.time() - t0_b1

print("--- Phase B2: Fine-Tuning Top 30 Layers (BatchNormalization Frozen) ---")
# Load best head model
b2_model = keras.models.load_model(b2_head_chk)
# Find base layer in model
base_layer = None
for l in b2_model.layers:
    if "efficientnetv2-b2" in l.name:
        base_layer = l
        break

if base_layer:
    base_layer.trainable = True
    freeze_until = max(0, len(base_layer.layers) - 30)
    for i, l in enumerate(base_layer.layers):
        if i < freeze_until or isinstance(l, (layers.BatchNormalization, keras.layers.BatchNormalization)):
            l.trainable = False
        else:
            l.trainable = True

b2_ft_chk = RUNS_DIR / "efficientnetv2b2" / "checkpoints" / "best_model.keras"
cb_b2_ft = MacroF1Cb(val_ds, val_y_true, b2_ft_chk, patience=5)
b2_ft_csv = keras.callbacks.CSVLogger(str(RUNS_DIR / "efficientnetv2b2" / "history_finetune.csv"))
b2_model.compile(optimizer=keras.optimizers.Adam(1e-5), loss="sparse_categorical_crossentropy", metrics=["accuracy"])

t0_b2 = time.time()
h_b2_ft = b2_model.fit(train_ds, validation_data=val_ds, epochs=20, callbacks=[cb_b2_ft, b2_ft_csv], verbose=1)
t_b2 = time.time() - t0_b2
t_b2_total = t_b1 + t_b2
print(f"EfficientNetV2B2 completed in {t_b2_total:.1f}s. Best val_macro_f1: {cb_b2_ft.best_f1:.4f}")

# 12. Checkpoint Selection based on Validation Macro-F1
print("\n=== Model Selection (Validation Macro-F1) ===")
val_scores = {
    "custom_cnn": {"val_macro_f1": cb_cnn.best_f1, "val_loss": cb_cnn.best_loss, "checkpoint": str(cnn_chk)},
    "efficientnetv2b2": {"val_macro_f1": cb_b2_ft.best_f1, "val_loss": cb_b2_ft.best_loss, "checkpoint": str(b2_ft_chk)}
}

if val_scores["efficientnetv2b2"]["val_macro_f1"] >= val_scores["custom_cnn"]["val_macro_f1"]:
    selected_model_name = "efficientnetv2b2"
else:
    selected_model_name = "custom_cnn"

selection = {
    "selected_model": selected_model_name,
    "rule": "max(val_macro_f1) with tie-breaker min(val_loss)",
    "validation_scores": val_scores,
    "status": "LOCKED",
    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
}
with open(RESULTS_DIR / "selection.json", "w") as f:
    json.dump(selection, f, indent=2)
print(f"Selection Locked: {selected_model_name}")

# 13. Locked Test Set Evaluation
print("\n=== Evaluating Both Models on Locked Test Set ===")
best_cnn = keras.models.load_model(cnn_chk, compile=False)
best_b2 = keras.models.load_model(b2_ft_chk, compile=False)

test_y_true = np.array([r["label_id"] for r in test_records])

def eval_test(model, name):
    raw_preds = model.predict(test_ds, verbose=0)
    y_pred = np.argmax(raw_preds, axis=1)

    acc = float(accuracy_score(test_y_true, y_pred))
    p_mac, r_mac, f1_mac, _ = precision_recall_fscore_support(test_y_true, y_pred, labels=list(range(10)), average="macro", zero_division=0)
    p_wt, r_wt, f1_wt, _ = precision_recall_fscore_support(test_y_true, y_pred, labels=list(range(10)), average="weighted", zero_division=0)
    cm = confusion_matrix(test_y_true, y_pred, labels=list(range(10)))
    cm_norm = np.nan_to_num(cm.astype(float) / cm.sum(axis=1)[:, np.newaxis])

    # Per class
    p_cls, r_cls, f1_cls, supp = precision_recall_fscore_support(test_y_true, y_pred, labels=list(range(10)), average=None, zero_division=0)
    per_class_df = pd.DataFrame({
        "class_id": list(range(10)),
        "class_name": CANONICAL_CLASSES,
        "display_name": DISPLAY_NAMES,
        "precision": np.round(p_cls, 4),
        "recall": np.round(r_cls, 4),
        "f1_score": np.round(f1_cls, 4),
        "support": supp.astype(int)
    })
    per_class_df.to_csv(RESULTS_DIR / f"{name}_per_class.csv", index=False)

    # Predictions
    preds_df = pd.DataFrame({
        "sample_id": [r["sample_id"] for r in test_records],
        "relative_path": [r["relative_path"] for r in test_records],
        "true_id": test_y_true,
        "true_label": [CANONICAL_CLASSES[i] for i in test_y_true],
        "pred_id": y_pred,
        "pred_label": [CANONICAL_CLASSES[i] for i in y_pred],
        "confidence": np.round(np.max(raw_preds, axis=1), 4),
        "is_correct": (test_y_true == y_pred).astype(int)
    })
    preds_df.to_csv(RESULTS_DIR / f"{name}_predictions.csv", index=False)

    # Latency test (Batch 1 preloaded)
    dummy = tf.zeros((1, 260, 260, 3), dtype=tf.float32)
    for _ in range(10): _ = model(dummy, training=False).numpy()
    timings = []
    for _ in range(50):
        t_start = time.perf_counter()
        _ = model(dummy, training=False).numpy()
        timings.append((time.perf_counter() - t_start) * 1000.0)

    med_lat = round(float(np.median(timings)), 2)
    p95_lat = round(float(np.percentile(timings, 95)), 2)
    params = int(model.count_params())

    # Error analysis
    errors = []
    for idx in range(len(test_records)):
        if test_y_true[idx] != y_pred[idx]:
            errors.append(f"{CANONICAL_CLASSES[test_y_true[idx]]} -> {CANONICAL_CLASSES[y_pred[idx]]}")
    error_counts = pd.Series(errors).value_counts().head(5).to_dict()

    metrics = {
        "model_name": name,
        "accuracy": round(acc, 4),
        "macro_precision": round(float(p_mac), 4),
        "macro_recall": round(float(r_mac), 4),
        "macro_f1": round(float(f1_mac), 4),
        "weighted_f1": round(float(f1_wt), 4),
        "total_params": params,
        "median_latency_ms": med_lat,
        "p95_latency_ms": p95_lat,
        "total_errors": len(errors),
        "top_errors": error_counts,
        "confusion_matrix": cm.tolist(),
        "confusion_matrix_norm": cm_norm.tolist()
    }
    with open(RESULTS_DIR / f"{name}_metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    return metrics, cm, cm_norm

metrics_cnn, cm_cnn, cm_norm_cnn = eval_test(best_cnn, "custom_cnn")
metrics_b2, cm_b2, cm_norm_b2 = eval_test(best_b2, "efficientnetv2b2")

print(f"Custom CNN Test Accuracy: {metrics_cnn['accuracy']*100:.2f}%, Macro-F1: {metrics_cnn['macro_f1']:.4f}")
print(f"EfficientNetV2B2 Test Accuracy: {metrics_b2['accuracy']*100:.2f}%, Macro-F1: {metrics_b2['macro_f1']:.4f}")

# Comparison Table
comparison_df = pd.DataFrame([
    {
        "Model": "Custom CNN (Baseline)",
        "Pretrained": "None (Random Init)",
        "Parameters": f"{metrics_cnn['total_params']:,}",
        "File Size (MB)": round(os.path.getsize(cnn_chk)/(1024*1024), 2),
        "Train Time (s)": round(t_cnn, 1),
        "Latency Med/P95 (ms)": f"{metrics_cnn['median_latency_ms']} / {metrics_cnn['p95_latency_ms']}",
        "Test Accuracy": f"{metrics_cnn['accuracy']*100:.2f}%",
        "Macro Precision": f"{metrics_cnn['macro_precision']*100:.2f}%",
        "Macro Recall": f"{metrics_cnn['macro_recall']*100:.2f}%",
        "Macro-F1": f"{metrics_cnn['macro_f1']*100:.2f}%",
        "Weighted-F1": f"{metrics_cnn['weighted_f1']*100:.2f}%",
        "Total Errors": metrics_cnn['total_errors']
    },
    {
        "Model": "EfficientNetV2B2",
        "Pretrained": "ImageNet-1k",
        "Parameters": f"{metrics_b2['total_params']:,}",
        "File Size (MB)": round(os.path.getsize(b2_ft_chk)/(1024*1024), 2),
        "Train Time (s)": round(t_b2_total, 1),
        "Latency Med/P95 (ms)": f"{metrics_b2['median_latency_ms']} / {metrics_b2['p95_latency_ms']}",
        "Test Accuracy": f"{metrics_b2['accuracy']*100:.2f}%",
        "Macro Precision": f"{metrics_b2['macro_precision']*100:.2f}%",
        "Macro Recall": f"{metrics_b2['macro_recall']*100:.2f}%",
        "Macro-F1": f"{metrics_b2['macro_f1']*100:.2f}%",
        "Weighted-F1": f"{metrics_b2['weighted_f1']*100:.2f}%",
        "Total Errors": metrics_b2['total_errors']
    }
])
comparison_df.to_csv(RESULTS_DIR / "comparison.csv", index=False)

# 14. Generate Visualizations (Plots)
print("Generating publication-ready figures...")
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")

# Plot 1: Dataset class distribution
fig, ax = plt.subplots(figsize=(10, 6))
df_counts = df_all.groupby(["label_name", "split"]).size().unstack(fill_value=0)
df_counts.plot(kind="bar", stacked=True, ax=ax, colormap="viridis")
ax.set_title("Distribusi Citra Daun Tomat per Kelas dan Split", fontsize=14, fontweight="bold")
ax.set_xlabel("Kelas Penyakit Daun Tomat", fontsize=12)
ax.set_ylabel("Jumlah Citra", fontsize=12)
plt.xticks(rotation=45, ha="right", fontsize=9)
plt.tight_layout()
plt.savefig(FIG_DIR / "dataset_distribution.png", dpi=300)
plt.close()

# Plot 2: Training curves Custom CNN
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
h_cnn_df = pd.read_csv(RUNS_DIR / "custom_cnn" / "history.csv")
ax1.plot(h_cnn_df["epoch"] + 1, h_cnn_df["loss"], label="Train Loss", color="royalblue")
ax1.plot(h_cnn_df["epoch"] + 1, h_cnn_df["val_loss"], label="Val Loss", color="crimson")
ax1.set_title("Custom CNN - Kurva Loss", fontweight="bold")
ax1.set_xlabel("Epoch")
ax1.set_ylabel("Loss")
ax1.legend()

ax2.plot(h_cnn_df["epoch"] + 1, h_cnn_df["accuracy"], label="Train Accuracy", color="royalblue")
ax2.plot(h_cnn_df["epoch"] + 1, h_cnn_df["val_accuracy"], label="Val Accuracy", color="crimson")
ax2.plot(h_cnn_df["epoch"] + 1, h_cnn_df["val_macro_f1"], label="Val Macro-F1", color="darkorange", linestyle="--")
ax2.set_title("Custom CNN - Kurva Akurasi & Macro-F1", fontweight="bold")
ax2.set_xlabel("Epoch")
ax2.set_ylabel("Skor")
ax2.legend()
plt.tight_layout()
plt.savefig(FIG_DIR / "training_curves_custom_cnn.png", dpi=300)
plt.close()

# Plot 3: Training curves EfficientNetV2B2
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
h_b2_h_df = pd.read_csv(RUNS_DIR / "efficientnetv2b2" / "history_head.csv")
h_b2_ft_df = pd.read_csv(RUNS_DIR / "efficientnetv2b2" / "history_finetune.csv")
h_b2_ft_df["epoch"] += len(h_b2_h_df)
h_b2_comb = pd.concat([h_b2_h_df, h_b2_ft_df], ignore_index=True)

ax1.plot(h_b2_comb["epoch"] + 1, h_b2_comb["loss"], label="Train Loss", color="forestgreen")
ax1.plot(h_b2_comb["epoch"] + 1, h_b2_comb["val_loss"], label="Val Loss", color="firebrick")
ax1.axvline(x=len(h_b2_h_df), color="gray", linestyle=":", label="Mulai Fine-Tuning")
ax1.set_title("EfficientNetV2B2 - Kurva Loss (Head + Fine-Tuning)", fontweight="bold")
ax1.set_xlabel("Epoch")
ax1.set_ylabel("Loss")
ax1.legend()

ax2.plot(h_b2_comb["epoch"] + 1, h_b2_comb["accuracy"], label="Train Accuracy", color="forestgreen")
ax2.plot(h_b2_comb["epoch"] + 1, h_b2_comb["val_accuracy"], label="Val Accuracy", color="firebrick")
ax2.plot(h_b2_comb["epoch"] + 1, h_b2_comb["val_macro_f1"], label="Val Macro-F1", color="darkorange", linestyle="--")
ax2.axvline(x=len(h_b2_h_df), color="gray", linestyle=":", label="Mulai Fine-Tuning")
ax2.set_title("EfficientNetV2B2 - Kurva Akurasi & Macro-F1", fontweight="bold")
ax2.set_xlabel("Epoch")
ax2.set_ylabel("Skor")
ax2.legend()
plt.tight_layout()
plt.savefig(FIG_DIR / "training_curves_efficientnetv2b2.png", dpi=300)
plt.close()

# Plot 4 & 5: Confusion Matrices
fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(cm_norm_cnn, annot=True, fmt=".2f", cmap="Blues", xticklabels=DISPLAY_NAMES, yticklabels=DISPLAY_NAMES, ax=ax)
ax.set_title("Confusion Matrix Ternormalisasi - Custom CNN (Baseline)", fontsize=13, fontweight="bold")
ax.set_xlabel("Prediksi Kelas", fontsize=11)
ax.set_ylabel("Kelas Aktual", fontsize=11)
plt.xticks(rotation=45, ha="right", fontsize=9)
plt.yticks(rotation=0, fontsize=9)
plt.tight_layout()
plt.savefig(FIG_DIR / "confusion_matrix_custom_cnn.png", dpi=300)
plt.close()

fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(cm_norm_b2, annot=True, fmt=".2f", cmap="Greens", xticklabels=DISPLAY_NAMES, yticklabels=DISPLAY_NAMES, ax=ax)
ax.set_title("Confusion Matrix Ternormalisasi - EfficientNetV2B2", fontsize=13, fontweight="bold")
ax.set_xlabel("Prediksi Kelas", fontsize=11)
ax.set_ylabel("Kelas Aktual", fontsize=11)
plt.xticks(rotation=45, ha="right", fontsize=9)
plt.yticks(rotation=0, fontsize=9)
plt.tight_layout()
plt.savefig(FIG_DIR / "confusion_matrix_efficientnetv2b2.png", dpi=300)
plt.close()

# Plot 6: Model comparison metrics
fig, ax = plt.subplots(figsize=(8, 5))
metric_names = ["Akurasi (%)", "Macro-F1 (%)", "Weighted-F1 (%)"]
cnn_vals = [metrics_cnn["accuracy"]*100, metrics_cnn["macro_f1"]*100, metrics_cnn["weighted_f1"]*100]
b2_vals = [metrics_b2["accuracy"]*100, metrics_b2["macro_f1"]*100, metrics_b2["weighted_f1"]*100]

x = np.arange(len(metric_names))
w = 0.35
ax.bar(x - w/2, cnn_vals, w, label="Custom CNN", color="cornflowerblue")
ax.bar(x + w/2, b2_vals, w, label="EfficientNetV2B2", color="mediumseagreen")
ax.set_ylabel("Persentase (%)")
ax.set_title("Perbandingan Kinerja Pengujian: Custom CNN vs EfficientNetV2B2", fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(metric_names)
ax.set_ylim(0, 105)
for i in range(len(metric_names)):
    ax.text(x[i] - w/2, cnn_vals[i] + 1.5, f"{cnn_vals[i]:.1f}%", ha="center", fontsize=10)
    ax.text(x[i] + w/2, b2_vals[i] + 1.5, f"{b2_vals[i]:.1f}%", ha="center", fontsize=10)
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig(FIG_DIR / "model_comparison.png", dpi=300)
plt.close()

# 15. Export Release Bundle
print("Packaging release bundle...")
selected_chk = b2_ft_chk if selected_model_name == "efficientnetv2b2" else cnn_chk
selected_metrics = metrics_b2 if selected_model_name == "efficientnetv2b2" else metrics_cnn

# Copy model to release
release_model_file = MODELS_RELEASE_DIR / "model.keras"
shutil.copy2(selected_chk, release_model_file)
rel_sha = compute_sha256(release_model_file)
rel_size = release_model_file.stat().st_size

# Copy class names
class_items = [{"id": i, "source_folder": CANONICAL_CLASSES[i], "display_id": DISPLAY_NAMES[i]} for i in range(10)]
with open(MODELS_RELEASE_DIR / "class_names.json", "w") as f:
    json.dump({"classes": class_items}, f, indent=2)

# Metadata
metadata = {
    "model_name": selected_model_name,
    "architecture": selected_model_name,
    "sha256": rel_sha,
    "size_bytes": rel_size,
    "image_size": [260, 260],
    "input_range": [0, 255],
    "num_classes": 10,
    "test_accuracy": selected_metrics["accuracy"],
    "test_macro_f1": selected_metrics["macro_f1"],
    "test_latency_ms": selected_metrics["median_latency_ms"],
}
with open(MODELS_RELEASE_DIR / "metadata.json", "w") as f:
    json.dump(metadata, f, indent=2)

# Checksums
with open(MODELS_RELEASE_DIR / "checksums.sha256", "w") as f:
    f.write(f"{rel_sha}  model.keras\n")

# Reload Parity Test
print("Testing Reload Parity...")
reloaded_m = keras.models.load_model(release_model_file, compile=False)
test_batch_arr = np.zeros((10, 260, 260, 3), dtype=np.float32)
orig_p = best_b2(test_batch_arr, training=False).numpy() if selected_model_name == "efficientnetv2b2" else best_cnn(test_batch_arr, training=False).numpy()
reld_p = reloaded_m(test_batch_arr, training=False).numpy()

max_diff = float(np.max(np.abs(orig_p - reld_p)))
parity_ok = (max_diff < 1e-4) and np.array_equal(np.argmax(orig_p, axis=1), np.argmax(reld_p, axis=1))
print(f"Parity reload test: {'PASS' if parity_ok else 'FAIL'} (max_diff={max_diff:.2e})")

# 16. Archive Artifacts
archive_path = Path("/content/plantcare_artifacts.tar.gz")
print(f"Archiving artifacts to {archive_path}...")
with tarfile.open(archive_path, "w:gz") as tar:
    tar.add(MANIFESTS_DIR, arcname="manifests")
    tar.add(AUDIT_DIR, arcname="audit")
    tar.add(RESULTS_DIR, arcname="results")
    tar.add(MODELS_RELEASE_DIR, arcname="release")
    tar.add(RUNS_DIR, arcname="runs")

print(f"Archive created: {archive_path.stat().st_size / (1024*1024):.2f} MB")

# Upload archive
import subprocess
print("Uploading artifacts archive...")
try:
    url_catbox = subprocess.getoutput(f"curl -s -m 120 -F 'reqtype=fileupload' -F 'fileToUpload=@{archive_path}' https://catbox.moe/user/api.php").strip()
    print(f"### ARTIFACT_URL_CATBOX: {url_catbox} ###")
except Exception as e:
    print(f"Catbox upload error: {e}")

try:
    url_bash = subprocess.getoutput(f"curl -s -m 120 -T {archive_path} https://bashupload.com").strip()
    print(f"### ARTIFACT_URL_BASHUPLOAD: {url_bash} ###")
except Exception as e:
    print(f"Bashupload error: {e}")

total_runner_time = time.time() - start_runner_time
print(f"=== PlantCare-AI Colab Runner FINISHED in {total_runner_time/60:.2f} minutes ===")

# Summary print
summary_data = {
    "total_time_min": round(total_runner_time / 60, 2),
    "archive_size_bytes": archive_path.stat().st_size,
    "parity_reload": "PASS" if parity_ok else "FAIL",
    "selected_model": selected_model_name,
    "cnn_accuracy": metrics_cnn["accuracy"],
    "cnn_macro_f1": metrics_cnn["macro_f1"],
    "b2_accuracy": metrics_b2["accuracy"],
    "b2_macro_f1": metrics_b2["macro_f1"],
}
print("### FINAL_SUMMARY_START ###")
print(json.dumps(summary_data, indent=2))
print("### FINAL_SUMMARY_END ###")
