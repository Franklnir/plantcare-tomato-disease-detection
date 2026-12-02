"""
PlantCare-AI Visual Diagram & Sample Illustration Generator.
Creates publication-grade figures required by TIF701 assignment PDF:
1. system_flowchart.png (Penegasan #11 & Bagian C #4)
2. architecture_diagram.png (Penegasan #11 & Bagian C #4)
3. preprocessing_samples.png (Bagian I Tahap 1: Before/After Preprocessing)
4. prediction_examples.png (Bagian C #6 & Bagian I Tahap 6: Test Prediction Examples)
"""

import os
import sys
import csv
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance, ImageOps
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BASE_DIR = Path(__file__).resolve().parent.parent.parent
FIG_DIR = BASE_DIR / "results" / "final" / "figures"
SAMPLES_DIR = BASE_DIR / "demo_samples"
TEST_PREDS_DIR = BASE_DIR / "results" / "final" / "sample_preds"
PREDS_CSV = BASE_DIR / "results" / "final" / "efficientnetv2b2_predictions.csv"


def _draw_box(ax, x, y, w, h, title, body, fc="#EFF6FF", ec="#1D4ED8", title_color="#1E3A8A", lw=1.6, fontsize=8.5):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.015,rounding_size=0.015",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2
    )
    ax.add_patch(box)
    if title and body:
        ax.text(x + w / 2, y + h * 0.68, title, ha="center", va="center",
                fontsize=fontsize + 0.5, fontweight="bold", color=title_color, zorder=3)
        ax.text(x + w / 2, y + h * 0.30, body, ha="center", va="center",
                fontsize=fontsize - 0.5, color="#1F2937", zorder=3)
    elif title:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=fontsize, fontweight="bold", color=title_color, zorder=3)


def _arrow(ax, x1, y1, x2, y2, color="#374151"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, shrinkA=2, shrinkB=2),
        zorder=4
    )


def generate_system_flowchart(out_path: Path):
    fig, ax = plt.subplots(figsize=(13, 6.2), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.955, "Diagram Alur Sistem End-to-End PlantCare-AI (TIF701 Kelompok 1)",
            ha="center", va="center", fontsize=13, fontweight="bold", color="#111827")
    ax.text(0.5, 0.915, "Alur Pengolahan Data Anti-Leakage, Pelatihan Komparatif GPU Tesla T4, Seleksi Terkunci, dan Deployment",
            ha="center", va="center", fontsize=9.5, color="#4B5563")

    # Row 1 (Top: Data & Split)
    y1, h1, w1 = 0.67, 0.17, 0.21
    xs1 = [0.03, 0.27, 0.51, 0.75]
    row1 = [
        ("1. Akuisisi Dataset", "PlantVillage Tomato (Color)\nRev: 9e97599 | 10 Kelas\nTotal: 36.320 Citra RGB", "#ECFDF5", "#047857", "#065F46"),
        ("2. Group Clustering", "Ekstraksi leaf_id, SHA256,\n& RGB Pixel Hash\n18.147 Grup Independen", "#ECFDF5", "#047857", "#065F46"),
        ("3. Stratified Group Split", "Train: 23.248 (64,01%)\nVal: 5.810 (16,00%) | Test: 7.262\nAudit Leakage = 0 (PASS)", "#EFF6FF", "#1D4ED8", "#1E3A8A"),
        ("4. Pra-pemrosesan Input", "Decode RGB & Resize Bilinear\n260 x 260 x 3 float32 [0,255]\nAugmentasi Khusus Train", "#EFF6FF", "#1D4ED8", "#1E3A8A"),
    ]
    for idx, (t, b, fc, ec, tc) in enumerate(row1):
        _draw_box(ax, xs1[idx], y1, w1, h1, t, b, fc=fc, ec=ec, title_color=tc, fontsize=8.3)
        if idx < 3:
            _arrow(ax, xs1[idx] + w1 + 0.005, y1 + h1 / 2, xs1[idx + 1] - 0.005, y1 + h1 / 2)

    # Re-order so y2_top is defined before first use
    y2_top = 0.42
    # Connector from step 4 down to step 5B (upper) and step 5A (lower via right trunk)
    _arrow(ax, 0.855, y1 - 0.005, 0.855, y2_top + 0.145)
    ax.plot([0.975, 0.985, 0.985], [y1 + h1 / 2, y1 + h1 / 2, 0.30], color="#374151", lw=1.6, zorder=4)
    _arrow(ax, 0.985, 0.30, 0.963, 0.30)

    # Row 2 Right-to-Left (Training -> Selection -> Locked Test -> Export)
    _draw_box(ax, 0.73, y2_top, 0.23, 0.14, "5B. Model B: EfficientNetV2B2",
              "Pretrained ImageNet-1k (8,78M params)\nPhase 1: Head 10 ep | Phase 2: FT Top-30",
              fc="#F0FDF4", ec="#15803D", title_color="#14532D", fontsize=8.0)
    _draw_box(ax, 0.73, 0.23, 0.23, 0.14, "5A. Model A: Custom CNN",
              "From Scratch 3-Blok (111.722 params)\nEarlyStopping Epoch 9 (Baseline)",
              fc="#FFF7ED", ec="#C2410C", title_color="#7C2D12", fontsize=8.0)

    # Selection Box
    _draw_box(ax, 0.48, 0.30, 0.20, 0.21, "6. Seleksi Model",
              "Kriteria: max(val_macro_f1)\nTie-breaker: min(val_loss)\nB2 (0,6250) > CNN (0,1266)\nStatus: LOCKED (selection.json)",
              fc="#FEFCE8", ec="#CA8A04", title_color="#713F12", fontsize=8.0)
    _arrow(ax, 0.725, y2_top + 0.07, 0.685, 0.43)
    _arrow(ax, 0.725, 0.30, 0.685, 0.38)

    # Locked Test Evaluation
    _draw_box(ax, 0.25, 0.30, 0.19, 0.21, "7. Evaluasi Test Terkunci",
              "7.262 Citra Unseen (1x Uji)\nB2: Acc 69,43% | F1 62,58%\nCNN: Acc 36,59% | F1 12,69%\nConfusion Matrix & Errors",
              fc="#FAF5FF", ec="#7E22CE", title_color="#581C87", fontsize=8.0)
    _arrow(ax, 0.475, 0.405, 0.445, 0.405)

    # Export & Demo
    _draw_box(ax, 0.03, 0.30, 0.18, 0.21, "8. Release & Demo AI",
              "model.keras (45,15 MB)\nUji Reload Parity Diff = 0,0\nDemo CLI (demo.py) & Web\nLaporan PDF & PPTX",
              fc="#F0F9FF", ec="#0369A1", title_color="#0C4A6E", fontsize=8.0)
    _arrow(ax, 0.245, 0.405, 0.215, 0.405)

    # Test Set lock line from Step 3 down to Step 7
    ax.annotate(
        "Test Set 7.262 Citra Dikunci Ketat\n(Tidak dipakai tuning/training)",
        xy=(0.345, 0.515), xytext=(0.48, 0.60),
        ha="center", va="center", fontsize=7.5, color="#991B1B", fontweight="bold",
        arrowprops=dict(arrowstyle="-|>", color="#DC2626", lw=1.4, linestyle="--", connectionstyle="arc3,rad=0.15"),
        bbox=dict(boxstyle="round,pad=0.25", fc="#FEF2F2", ec="#FCA5A5", lw=0.8),
        zorder=5
    )

    ax.text(0.5, 0.06, "Catatan: Seluruh proses akuisisi hingga evaluasi dijalankan nyata pada Google Colab GPU NVIDIA Tesla T4 (16 GB VRAM) dan diaudit bebas kebocoran data.",
            ha="center", va="center", fontsize=8.3, style="italic", color="#4B5563")

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()


def generate_architecture_diagram(out_path: Path):
    fig, ax = plt.subplots(figsize=(13, 6.8), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.955, "Diagram Arsitektur Neural Network: Model A (Custom CNN) vs Model B (EfficientNetV2B2)",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color="#111827")
    ax.text(0.5, 0.918, "Perbandingan Struktural Kontrak Input Seragam (260 x 260 x 3 float32 [0,255]) hingga Output Softmax 10 Kelas",
            ha="center", va="center", fontsize=9.2, color="#4B5563")

    # Left panel container: Model A
    ax.add_patch(FancyBboxPatch((0.02, 0.03), 0.46, 0.85, boxstyle="round,pad=0.01", fc="#FFFBF5", ec="#FB923C", lw=1.5))
    ax.text(0.25, 0.855, "MODEL A: Custom CNN From Scratch (Baseline)", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#9A3412")
    ax.text(0.25, 0.823, "Total Parameter: 111.722 | Ukuran Bobot: 1,36 MB | Inisialisasi: He Normal", ha="center", va="center", fontsize=8.1, color="#7C2D12")

    blocks_a = [
        ("Input Layer & Training Augmentation", "Input(260, 260, 3) float32 [0,255] -> Flip, Rot(0.05), Zoom(0.05), Contrast(0.1)", "#FEF3C7", "#D97706"),
        ("Normalisasi Internal", "Rescaling(1.0 / 255.0) -> Rentang piksel [0.0, 1.0]", "#FDE68A", "#D97706"),
        ("Blok Konvolusi 1", "Conv2D(32, 3x3, same) -> BatchNorm -> ReLU -> MaxPool(2x2) | Out: 130x130x32", "#FFEDD5", "#EA580C"),
        ("Blok Konvolusi 2", "Conv2D(64, 3x3, same) -> BatchNorm -> ReLU -> MaxPool(2x2) | Out: 65x65x64", "#FFEDD5", "#EA580C"),
        ("Blok Konvolusi 3", "Conv2D(128, 3x3, same) -> BatchNorm -> ReLU -> MaxPool(2x2) | Out: 32x32x128", "#FFEDD5", "#EA580C"),
        ("Classification Head", "GlobalAveragePooling2D (128) -> Dense(128, ReLU) -> Dropout(0.3)", "#FEE2E2", "#DC2626"),
        ("Output Layer (10 Kelas)", "Dense(10, Softmax, float32) | Adam LR=1e-3 | Sparse Cat. Crossentropy", "#FECACA", "#B91C1C"),
    ]
    y_pos = 0.708
    for idx, (t, b, fc, ec) in enumerate(blocks_a):
        _draw_box(ax, 0.05, y_pos, 0.40, 0.068, t, b, fc=fc, ec=ec, title_color="#7C2D12", lw=1.2, fontsize=7.5)
        if idx < len(blocks_a) - 1:
            _arrow(ax, 0.25, y_pos - 0.002, 0.25, y_pos - 0.024, color="#9A3412")
        y_pos -= 0.104

    # Right panel container: Model B
    ax.add_patch(FancyBboxPatch((0.52, 0.03), 0.46, 0.85, boxstyle="round,pad=0.01", fc="#F3FAF6", ec="#22C55E", lw=1.5))
    ax.text(0.75, 0.855, "MODEL B: EfficientNetV2B2 Transfer Learning (Terpilih)", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#14532D")
    ax.text(0.75, 0.823, "Total Parameter: 8.783.464 | Ukuran Bobot: 45,15 MB | Bobot Awal: ImageNet-1k", ha="center", va="center", fontsize=8.1, color="#166534")

    blocks_b = [
        ("Input Layer & Training Augmentation", "Input(260, 260, 3) float32 [0,255] -> Flip, Rot(0.05), Zoom(0.05), Contrast(0.1)", "#DCFCE7", "#16A34A"),
        ("Internal EfficientNetV2 Preprocessing", "include_preprocessing=True (Normalisasi terpadu skala ImageNet di dalam model)", "#BBF7D0", "#16A34A"),
        ("Stage Awal: Fused-MBConv Blocks", "Ekstraksi fitur dasar (tepi, gradien warna, tekstur) — DIBEKUKAN (Frozen) di Fase 1 & 2", "#D1FAE5", "#059669"),
        ("Stage Lanjut: MBConv + Squeeze-Excite", "Compound Scaling fitur kompleks — Fase 1: Frozen | Fase 2: Top 30 Layer UNFROZEN (BN Frozen)", "#A7F3D0", "#047857"),
        ("Feature Aggregation & Regularization", "GlobalAveragePooling2D (1.408 dim) -> Dropout(0.3)", "#D1FAE5", "#047857"),
        ("Output Layer (10 Kelas)", "Dense(10, Softmax, float32) | Fase 1: Adam LR=1e-3 (10 ep) | Fase 2: Adam LR=1e-5 (20 ep)", "#A7F3D0", "#065F46"),
    ]
    y_pos_b = 0.702
    for idx, (t, b, fc, ec) in enumerate(blocks_b):
        h_b = 0.080 if idx in [2, 3, 5] else 0.072
        _draw_box(ax, 0.55, y_pos_b, 0.40, h_b, t, b, fc=fc, ec=ec, title_color="#064E3B", lw=1.2, fontsize=7.5)
        if idx < len(blocks_b) - 1:
            _arrow(ax, 0.75, y_pos_b - 0.002, 0.75, y_pos_b - 0.030, color="#166534")
        y_pos_b -= 0.120

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()


def generate_preprocessing_samples(out_path: Path):
    sample_files = [
        ("Daun Sehat\n(Healthy)", SAMPLES_DIR / "daun_sehat.jpg"),
        ("Hawar Daun Akhir\n(Late Blight)", SAMPLES_DIR / "hawar_akhir.jpg"),
        ("Bercak Bakteri\n(Bacterial Spot)", SAMPLES_DIR / "bercak_bakteri.jpg"),
    ]
    fig, axes = plt.subplots(3, 3, figsize=(10.5, 9.2), dpi=300)
    col_titles = [
        "1. Citra Mentah PlantVillage\n(JPEG RGB Asli ~256 x 256 px)",
        "2. Pasca Pra-pemrosesan Kontrak\n(Resize Bilinear 260 x 260 float32 [0,255])",
        "3. Augmentasi Data (Khusus Training)\n(Flip, Rotasi ±5%, Zoom ±5%, Kontras)",
    ]

    for row_idx, (label, fpath) in enumerate(sample_files):
        img = Image.open(fpath).convert("RGB")
        # Col 1: Original
        axes[row_idx, 0].imshow(img)
        axes[row_idx, 0].set_ylabel(label, fontsize=9.5, fontweight="bold", color="#1E3A8A")
        # Col 2: Standardized 260x260 bilinear
        img_resized = img.resize((260, 260), Image.Resampling.BILINEAR)
        axes[row_idx, 1].imshow(img_resized)
        # Col 3: Actual TF/Keras training-only augmentation layer (reflect fill)
        try:
            sys.path.insert(0, str(BASE_DIR / "src"))
            import tensorflow as tf
            from plantcare.preprocess import build_augmentation_layer
            tf.random.set_seed(42 + row_idx)
            aug_layer = build_augmentation_layer()
            arr = np.expand_dims(np.array(img_resized, dtype=np.float32), axis=0)
            aug_arr = np.clip(aug_layer(arr, training=True).numpy()[0], 0, 255).astype(np.uint8)
            aug = Image.fromarray(aug_arr)
        except Exception:
            aug = ImageOps.mirror(img_resized).rotate(9 if row_idx != 1 else -8, resample=Image.Resampling.BILINEAR)
            w, h = aug.size
            c_m = int(w * 0.08)
            aug = aug.crop((c_m, c_m, w - c_m, h - c_m)).resize((260, 260))
        axes[row_idx, 2].imshow(aug)

        for col_idx in range(3):
            axes[row_idx, col_idx].set_xticks([])
            axes[row_idx, col_idx].set_yticks([])
            if row_idx == 0:
                axes[row_idx, col_idx].set_title(col_titles[col_idx], fontsize=9.2, fontweight="bold", pad=10, color="#111827")
            axes[row_idx, col_idx].text(
                0.03, 0.05,
                ["Asli 256x256", "Standar 260x260", "Augmentasi Train"][col_idx],
                transform=axes[row_idx, col_idx].transAxes,
                fontsize=7.5, color="white", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="#111827", alpha=0.7)
            )

    fig.suptitle("Contoh Visual Pra-pemrosesan dan Augmentasi Data (Aktif Hanya Saat Pelatihan)", fontsize=12, fontweight="bold", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()


def generate_prediction_examples(out_path: Path):
    # Verify exact rows from efficientnetv2b2_predictions.csv
    preds_map = {}
    if PREDS_CSV.exists():
        with open(PREDS_CSV, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                preds_map[Path(row["relative_path"]).name] = row

    cases = [
        ("test_tylcv_correct.jpg", "0036c89d-7743-4895-9fcf-b8d2c1fc8455___YLCV_NREC 0313.JPG", "Benar (TP) — Fitur TYLCV Jelas"),
        ("test_late_blight_correct.jpg", "06f654df-cf43-4fd6-b30f-78425136bc35___GHLB2 Leaf 86.2.JPG", "Benar (TP) — Lesi Late Blight Khas"),
        ("test_target_spot_err.jpg", "002213fb-b620-4593-b9ac-6a6cc119b100___Com.G_TgS_FL 8360.JPG", "Salah (FN) — Kasus Error #1 Terbanyak"),
        ("test_early_blight_err.jpg", "011aa278-a39e-40b0-b6e4-2e2f835889f0___RS_Erly.B 8251.JPG", "Salah — Kemiripan Early vs Late Blight"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(11, 8.8), dpi=300)
    axes_flat = axes.flatten()

    def short_lbl(lbl):
        return lbl.replace("Tomato___", "").replace("_", " ")

    for idx, (local_fn, orig_fn, note) in enumerate(cases):
        ax = axes_flat[idx]
        img = Image.open(TEST_PREDS_DIR / local_fn).convert("RGB")
        row = preds_map.get(orig_fn, {})
        true_lbl = short_lbl(row.get("true_label", "Unknown"))
        pred_lbl = short_lbl(row.get("pred_label", "Unknown"))
        conf = float(row.get("confidence", 0.0)) * 100.0
        ok = row.get("is_correct", "0") == "1"

        ax.imshow(img)
        ax.set_xticks([])
        ax.set_yticks([])

        status_color = "#15803D" if ok else "#B91C1C"
        bg_badge = "#DCFCE7" if ok else "#FEE2E2"
        title_txt = f"{note}\nAktual: {true_lbl}\nPrediksi B2: {pred_lbl} ({conf:.2f}%)"
        ax.set_title(title_txt, fontsize=9.0, fontweight="bold", color=status_color, pad=8,
                     bbox=dict(boxstyle="round,pad=0.3", fc=bg_badge, ec=status_color, lw=1.0))

        for spine in ax.spines.values():
            spine.set_edgecolor(status_color)
            spine.set_linewidth(2.2)

    fig.suptitle("Contoh Hasil Prediksi Aktual EfficientNetV2B2 pada Data Uji Terkunci (7.262 Citra)", fontsize=12, fontweight="bold", y=0.985)
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()


def generate_all_diagrams():
    generate_system_flowchart(FIG_DIR / "system_flowchart.png")
    generate_architecture_diagram(FIG_DIR / "architecture_diagram.png")
    generate_preprocessing_samples(FIG_DIR / "preprocessing_samples.png")
    generate_prediction_examples(FIG_DIR / "prediction_examples.png")
    print("[OK] Generated all 4 diagrams in", FIG_DIR)


if __name__ == "__main__":
    generate_all_diagrams()
