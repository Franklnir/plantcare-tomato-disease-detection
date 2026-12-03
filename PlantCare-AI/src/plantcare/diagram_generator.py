"""
PlantCare-AI IEEE Academic Diagram & Figure Generator
Produces restrained, publication-grade academic figures using Times New Roman typography,
clean orthogonal flowchart routing, ISO symbols, and exact verified Keras layer tensor shapes:
1. system_flowchart.png     (ISO-style end-to-end methodological pipeline)
2. architecture_diagram.png (Dual NN architecture with exact tensor shapes & parameter counts)
3. preprocessing_samples.png (Authentic TF/Keras before/after preprocessing & train augmentation)
4. prediction_examples.png   (Locked test-set prediction examples with exact evaluation scores)
"""

import sys
import csv
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

BASE_DIR = Path(__file__).resolve().parent.parent.parent
FIG_DIR = BASE_DIR / "results" / "final" / "figures"
SAMPLES_DIR = BASE_DIR / "demo_samples"
TEST_PREDS_DIR = BASE_DIR / "results" / "final" / "sample_preds"
PREDS_CSV = BASE_DIR / "results" / "final" / "efficientnetv2b2_predictions.csv"


def _configure_academic_rc():
    avail = {f.name for f in fm.fontManager.ttflist}
    font_name = "Times New Roman" if "Times New Roman" in avail else "DejaVu Serif"
    plt.rcParams.update({
        "font.family": font_name,
        "mathtext.fontset": "stix",
        "axes.edgecolor": "#334155",
        "axes.linewidth": 0.8,
        "text.color": "#0F172A",
    })


def _rect(ax, x, y, w, h, title, body="", fc="#FFFFFF", ec="#1E3A5F",
          tc="#0F172A", lw=1.1, ls="-", r=0.0, fs_t=8.6, fs_b=7.6,
          hatch=None, align="center"):
    if r > 0:
        patch = FancyBboxPatch(
            (x, y), w, h,
            boxstyle=f"round,pad=0.0,rounding_size={r}",
            facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls,
            hatch=hatch, zorder=3
        )
    else:
        patch = Rectangle(
            (x, y), w, h,
            facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls,
            hatch=hatch, zorder=3
        )
    ax.add_patch(patch)

    cx = x + w / 2 if align == "center" else x + 0.015
    if title and body:
        ax.text(cx, y + h * 0.67, title, ha=align, va="center",
                fontsize=fs_t, fontweight="bold", color=tc, zorder=4)
        ax.text(cx, y + h * 0.30, body, ha=align, va="center",
                fontsize=fs_b, color="#334155", linespacing=1.25, zorder=4)
    elif title:
        ax.text(cx, y + h / 2, title, ha=align, va="center",
                fontsize=fs_t, fontweight="bold", color=tc, linespacing=1.25, zorder=4)


def _diamond(ax, cx, cy, w, h, label, fc="#F8FAFC", ec="#1E3A5F", lw=1.2, fs=7.8):
    pts = np.array([
        [cx, cy + h / 2],
        [cx + w / 2, cy],
        [cx, cy - h / 2],
        [cx - w / 2, cy],
    ])
    poly = Polygon(pts, closed=True, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3)
    ax.add_patch(poly)
    ax.text(cx, cy, label, ha="center", va="center", fontsize=fs,
            fontweight="bold", color="#0F172A", linespacing=1.2, zorder=4)


def _arrow(ax, x1, y1, x2, y2, color="#1E293B", lw=1.15, ls="-"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.25",
                        color=color, lw=lw, linestyle=ls, shrinkA=0, shrinkB=0),
        zorder=5
    )


def _ortho_line(ax, pts, color="#1E293B", lw=1.15, ls="-", arrow_end=True):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if arrow_end and len(pts) >= 2:
        if len(pts) > 2:
            ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, linestyle=ls, zorder=5)
        _arrow(ax, xs[-2], ys[-2], xs[-1], ys[-1], color=color, lw=lw, ls=ls)
    else:
        ax.plot(xs, ys, color=color, lw=lw, linestyle=ls, zorder=5)


def generate_system_flowchart(out_path: Path):
    _configure_academic_rc()
    fig, ax = plt.subplots(figsize=(12.8, 6.4), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Formal Academic Title Header
    ax.text(0.5, 0.96, "Diagram Alur Metodologi End-to-End PlantCare-AI (Kelompok 1 — TIF701)",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.922, "Pipeline Reproducible Berbasis Protokol Anti-Data Leakage Group Split pada GPU NVIDIA Tesla T4",
            ha="center", va="center", fontsize=9.2, style="italic", color="#475569")

    # Grouped Stage Containers (subtle academic dashed frames)
    _rect(ax, 0.02, 0.62, 0.96, 0.26, "", fc="#F8FAFC", ec="#94A3B8", lw=0.9, ls="--")
    ax.text(0.032, 0.858, "TAHAP I: AKUISISI DATA, KLASTERING GRUP DAUN, & PRA-PEMROSESAN",
            ha="left", va="center", fontsize=8.0, fontweight="bold", color="#1E3A5F")

    _rect(ax, 0.56, 0.14, 0.42, 0.43, "", fc="#F8FAFC", ec="#94A3B8", lw=0.9, ls="--")
    ax.text(0.575, 0.548, "TAHAP II: PELATIHAN KOMPARATIF (GPU T4)",
            ha="left", va="center", fontsize=8.0, fontweight="bold", color="#1E3A5F")

    _rect(ax, 0.02, 0.14, 0.50, 0.43, "", fc="#F8FAFC", ec="#94A3B8", lw=0.9, ls="--")
    ax.text(0.032, 0.548, "TAHAP III & IV: SELEKSI & EVALUASI",
            ha="left", va="center", fontsize=8.0, fontweight="bold", color="#1E3A5F")

    # Row 1 Blocks (evenly spaced, exact zero-overlap coordinates)
    y1, h1, w1 = 0.655, 0.17, 0.195
    xs1 = [0.04, 0.285, 0.53, 0.775]

    # Step 1: Terminator capsule (Start / Data Acquisition)
    _rect(ax, xs1[0], y1, w1, h1,
          "Mulai / Akuisisi Data",
          "PlantVillage Tomato (Color)\nRev. 9e97599 | CC BY-SA 3.0\nN = 36.320 Citra | 10 Kelas",
          fc="#FFFFFF", ec="#0F766E", tc="#0F766E", lw=1.25, r=0.045, fs_t=8.6, fs_b=7.5)

    # Step 2: Process
    _rect(ax, xs1[1], y1, w1, h1,
          "Klastering Identitas Daun",
          "Connected Components:\nleaf_id + SHA256 + Pixel Hash\n18.147 Grup Independen",
          fc="#FFFFFF", ec="#1E3A5F", tc="#1E3A5F", lw=1.15, fs_t=8.6, fs_b=7.5)

    # Step 3: Process + Audit
    _rect(ax, xs1[2], y1, w1, h1,
          "StratifiedGroupKFold",
          "Train: 23.248 (64,01%)\nVal: 5.810 | Test: 7.262\nAudit Leakage = 0 (PASS)",
          fc="#FFFFFF", ec="#1E3A5F", tc="#1E3A5F", lw=1.15, fs_t=8.6, fs_b=7.5)

    # Step 4: Preprocessing
    _rect(ax, xs1[3], y1, w1, h1,
          "Kontrak Pra-pemrosesan",
          "Resize Bilinear 260×260×3\nfloat32 [0, 255] (Train/Val/Test)\nAugmentasi Aktif Saat Train",
          fc="#FFFFFF", ec="#1E3A5F", tc="#1E3A5F", lw=1.15, fs_t=8.6, fs_b=7.5)

    for i in range(3):
        _arrow(ax, xs1[i] + w1, y1 + h1 / 2, xs1[i + 1], y1 + h1 / 2)

    # Row 2 Right Side: Parallel Model Training (5B Top, 5A Bottom)
    _rect(ax, 0.60, 0.37, 0.35, 0.145,
          "Model B: EfficientNetV2B2 (Transfer Learning)",
          "Bobot ImageNet-1k (8.783.464 params | 45,15 MB)\nFase 1: Head (10 ep, LR 1e-3) | Fase 2: FT Top-30 (20 ep, LR 1e-5)",
          fc="#FFFFFF", ec="#0F766E", tc="#0F766E", lw=1.2, fs_t=8.3, fs_b=7.2)

    _rect(ax, 0.60, 0.175, 0.35, 0.145,
          "Model A: Custom CNN (Baseline from Scratch)",
          "3-Blok Conv2D (111.722 params | 1,36 MB | He Init)\nAdam LR 1e-3 | EarlyStopping Berhenti di Epoch 9",
          fc="#FFFFFF", ec="#9A3412", tc="#9A3412", lw=1.2, fs_t=8.3, fs_b=7.2)

    # Orthogonal feed from Step 4 down into 5B and 5A cleanly inside canvas
    _ortho_line(ax, [(0.8725, y1), (0.8725, 0.59), (0.962, 0.59), (0.962, 0.4425), (0.95, 0.4425)], arrow_end=True)
    _ortho_line(ax, [(0.962, 0.4425), (0.962, 0.2475), (0.95, 0.2475)], arrow_end=True)

    # Selection Diamond & Steps 6, 7
    _diamond(ax, 0.435, 0.345, 0.155, 0.175,
             "Seleksi Model\nmax(val_macro_f1)\nB2: 0,6250\nCNN: 0,1266",
             fc="#FFFFFF", ec="#1E3A5F", lw=1.15, fs=7.3)

    # Arrows from 5B & 5A into Diamond
    _ortho_line(ax, [(0.60, 0.4425), (0.54, 0.4425), (0.54, 0.345), (0.5125, 0.345)], arrow_end=True)
    _ortho_line(ax, [(0.60, 0.2475), (0.54, 0.2475), (0.54, 0.345)], arrow_end=False)

    # Step 6: Locked Test Evaluation
    _rect(ax, 0.195, 0.265, 0.145, 0.16,
          "Uji Test Terkunci",
          "N = 7.262 Citra Unseen\nB2: Acc 69,43% | F1 62,58%\nCNN: Acc 36,59% | F1 12,69%",
          fc="#FFFFFF", ec="#1E3A5F", tc="#1E3A5F", lw=1.15, fs_t=8.0, fs_b=7.1)
    _arrow(ax, 0.3575, 0.345, 0.34, 0.345)

    # Step 7: Terminator (Release & Demo)
    _rect(ax, 0.035, 0.265, 0.135, 0.16,
          "Selesai / Release",
          "model.keras (45,15 MB)\nParity Diff = 0,0\nDemo CLI & Web App",
          fc="#FFFFFF", ec="#0F766E", tc="#0F766E", lw=1.25, r=0.04, fs_t=8.0, fs_b=7.1)
    _arrow(ax, 0.195, 0.345, 0.17, 0.345)

    # Locked Test Set Guard Line (Step 3 down to Step 6) cleanly routed right of Stage III label
    _ortho_line(ax, [(0.60, y1), (0.60, 0.595), (0.295, 0.595), (0.295, 0.425)],
                color="#991B1B", lw=1.1, ls="--", arrow_end=True)
    ax.text(0.455, 0.595, "Himpunan Uji (7.262 Citra) Dikunci Ketat — Tidak Digunakan saat Training/Seleksi",
            ha="center", va="center", fontsize=7.4, fontweight="bold", color="#991B1B",
            bbox=dict(boxstyle="square,pad=0.22", fc="#FEF2F2", ec="#DC2626", lw=0.75), zorder=6)

    # Bottom Legend Strip
    ax.text(0.5, 0.07,
            "Keterangan Simbol:   Kapsul = Awal / Akhir Pipeline   |   Persegi Panjang = Tahap Pemrosesan   |   Belah Ketupat = Keputusan Seleksi   |   Garis Putus-Putus Merah = Isolasi Data Uji Anti-Leakage",
            ha="center", va="center", fontsize=7.8, color="#334155")

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close()


def generate_architecture_diagram(out_path: Path):
    _configure_academic_rc()
    fig, ax = plt.subplots(figsize=(12.8, 7.1), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.962, "Arsitektur Dual Jaringan Syaraf Konvolusional: Model A (Custom CNN) vs Model B (EfficientNetV2B2)",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.928, "Spesifikasi Dimensi Tensor Lapisan demi Lapisan dan Rincian Parameter Terverifikasi dari Implementasi Keras v3",
            ha="center", va="center", fontsize=9.2, style="italic", color="#475569")

    # Panel containers (a) and (b)
    _rect(ax, 0.02, 0.095, 0.465, 0.805, "", fc="#FAFAFA", ec="#9A3412", lw=1.2)
    ax.text(0.2525, 0.875, "(a) Model A: Custom CNN From Scratch (Baseline)", ha="center", va="center",
            fontsize=10.2, fontweight="bold", color="#7C2D12")
    ax.text(0.2525, 0.846, "111.722 Parameter Total (111.274 Trainable) | Ukuran: 1,36 MB | He Normal",
            ha="center", va="center", fontsize=8.0, color="#475569")

    _rect(ax, 0.515, 0.095, 0.465, 0.805, "", fc="#FAFAFA", ec="#0F766E", lw=1.2)
    ax.text(0.7475, 0.875, "(b) Model B: EfficientNetV2B2 Transfer Learning (Rilis Terpilih)", ha="center", va="center",
            fontsize=10.2, fontweight="bold", color="#065F46")
    ax.text(0.7475, 0.846, "8.783.464 Parameter Total | Ukuran: 45,15 MB | Bobot Awal: ImageNet-1k",
            ha="center", va="center", fontsize=8.0, color="#475569")

    # Model A Layers with exact tensor shapes
    blocks_a = [
        ("Input & Training Augmentation", "Input RGB float32 [0,255] + RandomFlip/Rot/Zoom/Contrast", "#FFFFFF", "#475569", ":", "(260 × 260 × 3)"),
        ("Normalisasi Internal", "Rescaling(1.0 / 255.0) → rentang [0.0, 1.0]", "#FFFFFF", "#1E3A5F", "-", "(260 × 260 × 3)"),
        ("Blok Konvolusi 1  [992 params]", "Conv2D(32, 3×3, same) + BatchNorm + ReLU + MaxPool(2×2)", "#FFF7ED", "#9A3412", "-", "(130 × 130 × 32)"),
        ("Blok Konvolusi 2  [18.688 params]", "Conv2D(64, 3×3, same) + BatchNorm + ReLU + MaxPool(2×2)", "#FFF7ED", "#9A3412", "-", "(65 × 65 × 64)"),
        ("Blok Konvolusi 3  [74.240 params]", "Conv2D(128, 3×3, same) + BatchNorm + ReLU + MaxPool(2×2)", "#FFF7ED", "#9A3412", "-", "(32 × 32 × 128)"),
        ("Agregasi & Dense  [16.512 params]", "GlobalAveragePooling2D → Dense(128, ReLU) → Dropout(0,3)", "#F1F5F9", "#1E3A5F", "-", "(128)"),
        ("Output Layer  [1.290 params]", "Dense(10, Softmax, float32) | Adam LR=1e-3 | Sparse Cat. CE", "#FEF2F2", "#991B1B", "-", "(10 Kelas)"),
    ]
    ya = 0.755
    ha = 0.062
    step_a = 0.104
    for idx, (t, b, fc, ec, ls, shp) in enumerate(blocks_a):
        _rect(ax, 0.045, ya, 0.34, ha, t, b, fc=fc, ec=ec, tc=ec, lw=1.1, ls=ls, fs_t=8.0, fs_b=7.1)
        ax.text(0.432, ya + ha / 2, shp, ha="center", va="center", fontsize=7.4, fontweight="bold", color="#334155")
        if idx < len(blocks_a) - 1:
            _arrow(ax, 0.215, ya, 0.215, ya - (step_a - ha), color="#334155", lw=1.05)
        ya -= step_a

    # Column header for tensor dimension
    ax.text(0.432, 0.822, "Shape", ha="center", va="center", fontsize=7.5, fontweight="bold", style="italic", color="#64748B")
    ax.text(0.928, 0.822, "Shape", ha="center", va="center", fontsize=7.5, fontweight="bold", style="italic", color="#64748B")

    # Model B Layers with exact tensor shapes
    # Nested Backbone group box for blocks 1..3 (indices 1, 2, 3)
    _rect(ax, 0.530, 0.360, 0.360, 0.352, "", fc="#FFFFFF", ec="#0F766E", lw=0.9, ls="-.")
    ax.text(0.537, 0.696, "Backbone EfficientNetV2B2\n(349 layer | 8.769.374 params)",
            ha="left", va="center", fontsize=6.9, fontweight="bold", style="italic", color="#0F766E", zorder=5)

    blocks_b = [
        ("Input & Training Augmentation", "Input RGB float32 [0,255] + RandomFlip/Rot/Zoom/Contrast", "#FFFFFF", "#475569", ":", "(260 × 260 × 3)"),
        ("Pre-processing & Stage Awal (Frozen)", "include_preprocessing=True + Fused-MBConv (ImageNet-1k Frozen)", "#F1F5F9", "#64748B", "--", "(260×260×3 → mid)"),
        ("Backbone Tengah (Frozen)", "Blok MBConv + Squeeze-Excite (319 lapisan bawah tetap beku)", "#F1F5F9", "#64748B", "--", "(17 × 17 × N)"),
        ("Top-30 Layers Backbone  [Fine-Tuning]", "Fase 1: Frozen | Fase 2: Top 30 Layer Unfrozen (BatchNorm Frozen)", "#ECFDF5", "#0F766E", "-", "(9 × 9 × 1408)"),
        ("Feature Aggregation & Dropout", "GlobalAveragePooling2D (1.408 dim) → Dropout(0,3)", "#F1F5F9", "#1E3A5F", "-", "(1408)"),
        ("Output Layer  [14.090 params]", "Dense(10, Softmax, float32) | F1 LR=1e-3 (10 ep) → F2 LR=1e-5 (20 ep)", "#ECFDF5", "#065F46", "-", "(10 Kelas)"),
    ]
    yb_coords = [0.742, 0.608, 0.490, 0.372, 0.242, 0.125]
    hb = 0.072
    for idx, (t, b, fc, ec, ls, shp) in enumerate(blocks_b):
        yb = yb_coords[idx]
        _rect(ax, 0.542, yb, 0.336, hb, t, b, fc=fc, ec=ec, tc=ec, lw=1.05, ls=ls, fs_t=7.9, fs_b=6.9)
        ax.text(0.928, yb + hb / 2, shp, ha="center", va="center", fontsize=7.4, fontweight="bold", color="#334155")
        if idx < len(blocks_b) - 1:
            next_top = yb_coords[idx + 1] + hb
            _arrow(ax, 0.71, yb, 0.71, next_top, color="#334155", lw=1.05)

    # Academic Legend Strip
    _rect(ax, 0.02, 0.015, 0.96, 0.06, "", fc="#FFFFFF", ec="#CBD5E1", lw=0.8)
    _rect(ax, 0.04, 0.028, 0.03, 0.034, "", fc="#FFF7ED", ec="#0F766E", lw=1.1, ls="-")
    ax.text(0.08, 0.045, "Garis Penuh = Lapisan Trainable (Bobot Diperbarui)", ha="left", va="center", fontsize=7.8, color="#1E293B")

    _rect(ax, 0.39, 0.028, 0.03, 0.034, "", fc="#F1F5F9", ec="#64748B", lw=1.1, ls="--")
    ax.text(0.43, 0.045, "Garis Putus = Lapisan Frozen (Bobot ImageNet / BN Dikunci)", ha="left", va="center", fontsize=7.8, color="#1E293B")

    _rect(ax, 0.75, 0.028, 0.03, 0.034, "", fc="#FFFFFF", ec="#475569", lw=1.1, ls=":")
    ax.text(0.79, 0.045, "Garis Titik = Aktif Hanya Saat Training", ha="left", va="center", fontsize=7.8, color="#1E293B")

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close()


def generate_preprocessing_samples(out_path: Path):
    _configure_academic_rc()
    sample_files = [
        ("(a) Daun Sehat\n(Healthy)", SAMPLES_DIR / "daun_sehat.jpg"),
        ("(b) Hawar Daun Akhir\n(Late Blight)", SAMPLES_DIR / "hawar_akhir.jpg"),
        ("(c) Bercak Bakteri\n(Bacterial Spot)", SAMPLES_DIR / "bercak_bakteri.jpg"),
    ]
    fig, axes = plt.subplots(3, 3, figsize=(10.2, 9.0), dpi=250)
    col_titles = [
        "Tahap 1: Citra Mentah\n(JPEG RGB Asli ~256 × 256 px)",
        "Tahap 2: Kontrak Masukan Standar\n(Resize Bilinear 260 × 260 float32 [0,255])",
        "Tahap 3: Augmentasi Geometris\n(Aktif Khusus Fase Pelatihan)",
    ]

    sys.path.insert(0, str(BASE_DIR / "src"))
    import tensorflow as tf
    from plantcare.preprocess import build_augmentation_layer

    for row_idx, (label, fpath) in enumerate(sample_files):
        img = Image.open(fpath).convert("RGB")
        axes[row_idx, 0].imshow(img)
        axes[row_idx, 0].set_ylabel(label, fontsize=9.5, fontweight="bold", color="#0F172A")

        img_resized = img.resize((260, 260), Image.Resampling.BILINEAR)
        axes[row_idx, 1].imshow(img_resized)

        tf.random.set_seed(42 + row_idx)
        aug_layer = build_augmentation_layer()
        arr = np.expand_dims(np.array(img_resized, dtype=np.float32), axis=0)
        aug_arr = np.clip(aug_layer(arr, training=True).numpy()[0], 0, 255).astype(np.uint8)
        aug = Image.fromarray(aug_arr)
        axes[row_idx, 2].imshow(aug)

        for col_idx in range(3):
            ax = axes[row_idx, col_idx]
            ax.set_xticks([])
            ax.set_yticks([])
            for sp in ax.spines.values():
                sp.set_edgecolor("#475569")
                sp.set_linewidth(0.9)
            if row_idx == 0:
                ax.set_title(col_titles[col_idx], fontsize=9.2, fontweight="bold", pad=8, color="#0F172A")

    fig.suptitle("Ilustrasi Pra-pemrosesan dan Augmentasi Pipeline TensorFlow/Keras", fontsize=11.8, fontweight="bold", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.955])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=250, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close()


def generate_prediction_examples(out_path: Path):
    _configure_academic_rc()
    preds_map = {}
    if PREDS_CSV.exists():
        with open(PREDS_CSV, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                preds_map[Path(row["relative_path"]).name] = row

    cases = [
        ("test_tylcv_correct.jpg", "0036c89d-7743-4895-9fcf-b8d2c1fc8455___YLCV_NREC 0313.JPG", "(a) Prediksi Benar — Fitur Klorosis & Menggulung Jelas"),
        ("test_late_blight_correct.jpg", "06f654df-cf43-4fd6-b30f-78425136bc35___GHLB2 Leaf 86.2.JPG", "(b) Prediksi Benar — Nekrosis Luas Late Blight"),
        ("test_target_spot_err.jpg", "002213fb-b620-4593-b9ac-6a6cc119b100___Com.G_TgS_FL 8360.JPG", "(c) Kesalahan #1 (False Healthy) — Bercak Sangat Minor"),
        ("test_early_blight_err.jpg", "011aa278-a39e-40b0-b6e4-2e2f835889f0___RS_Erly.B 8251.JPG", "(d) Kesalahan Inter-Kelas — Kemiripan Early vs Late Blight"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(10.5, 8.6), dpi=250)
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

        status_color = "#065F46" if ok else "#991B1B"
        bg_box = "#F8FAFC"
        title_txt = f"{note}\nAktual: {true_lbl}\nPrediksi: {pred_lbl} ({conf:.2f}%)"
        ax.set_title(title_txt, fontsize=8.3, fontweight="bold", color=status_color, pad=6,
                     bbox=dict(boxstyle="square,pad=0.32", fc=bg_box, ec=status_color, lw=0.9))

        for spine in ax.spines.values():
            spine.set_edgecolor(status_color)
            spine.set_linewidth(1.5)

    fig.suptitle("Sampel Prediksi Aktual EfficientNetV2B2 pada Himpunan Data Uji Terkunci (N = 7.262)",
                 fontsize=11.5, fontweight="bold", y=0.985)
    plt.tight_layout(rect=[0, 0, 1, 0.955])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=250, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close()


def generate_system_flowchart_part1(out_path: Path):
    """Part 1 flowchart (large readable A4 width): Data acquisition, grouping, split & preprocessing."""
    _configure_academic_rc()
    fig, ax = plt.subplots(figsize=(8.6, 3.2), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.935, "Diagram Alur Sistem (Bagian 1): Persiapan Data, Split Anti-Leakage, & Pra-pemrosesan",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.87, "Tahap I — Akuisisi Dataset PlantVillage, Pengelompokan Identitas Daun, dan Kontrak Input Seragam",
            ha="center", va="center", fontsize=8.8, style="italic", color="#475569")

    _rect(ax, 0.015, 0.17, 0.97, 0.63, "", fc="#F8FAFC", ec="#94A3B8", lw=0.95, ls="--")
    ax.text(0.03, 0.76, "TAHAP I: AKUISISI DATA, KLASTERING GRUP DAUN, & PRA-PEMROSESAN",
            ha="left", va="center", fontsize=8.4, fontweight="bold", color="#1E3A5F")

    y1, h1, w1 = 0.355, 0.355, 0.21
    xs1 = [0.035, 0.275, 0.515, 0.755]
    steps = [
        ("Mulai / Akuisisi Data", "PlantVillage Tomato (Color)\nRev. 9e97599 | CC BY-SA 3.0\nN = 36.320 Citra | 10 Kelas", "#FFFFFF", "#0F766E", 1.35, 0.045),
        ("Klastering Identitas Daun", "Connected Components:\nleaf_id + SHA256 + Pixel Hash\n18.147 Grup Independen", "#FFFFFF", "#1E3A5F", 1.25, 0.0),
        ("StratifiedGroupKFold", "Train: 23.248 (64,01%)\nVal: 5.810 (16,00%)\nTest: 7.262 (19,99%) | 0 Leakage", "#FFFFFF", "#1E3A5F", 1.25, 0.0),
        ("Kontrak Pra-pemrosesan", "Resize Bilinear 260×260×3\nfloat32 [0, 255] (Semua Split)\nAugmentasi Khusus Saat Train", "#FFFFFF", "#1E3A5F", 1.25, 0.0),
    ]
    for idx, (t, b, fc, ec, lw, r) in enumerate(steps):
        _rect(ax, xs1[idx], y1, w1, h1, t, b, fc=fc, ec=ec, tc=ec, lw=lw, r=r, fs_t=9.2, fs_b=8.1)
        if idx < 3:
            _arrow(ax, xs1[idx] + w1, y1 + h1 / 2, xs1[idx + 1], y1 + h1 / 2, lw=1.25)

    # Guard indicator & handoff note
    _ortho_line(ax, [(0.62, y1), (0.62, 0.24), (0.965, 0.24)], color="#991B1B", lw=1.15, ls="--", arrow_end=True)
    ax.text(0.49, 0.24, "Himpunan Uji (7.262 Citra) Dikunci Ketat  →  Langsung ke Evaluasi Tahap III (Gambar 4)",
            ha="center", va="center", fontsize=8.0, fontweight="bold", color="#991B1B",
            bbox=dict(boxstyle="square,pad=0.22", fc="#FEF2F2", ec="#DC2626", lw=0.8), zorder=6)

    ax.text(0.5, 0.075,
            "Keluaran Menuju Tahap II (Gambar 4):  Data Train & Validation Terproses (260×260×3)  +  Himpunan Uji Terkunci",
            ha="center", va="center", fontsize=8.3, color="#334155")

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close()


def generate_system_flowchart_part2(out_path: Path):
    """Part 2 flowchart (large readable A4 width): GPU training, model selection, locked test & release."""
    _configure_academic_rc()
    fig, ax = plt.subplots(figsize=(8.6, 4.1), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.945, "Diagram Alur Sistem (Bagian 2): Pelatihan GPU, Seleksi, Evaluasi, & Release",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color="#0F172A")
    ax.text(0.5, 0.892, "Tahap II–IV — Eksekusi NVIDIA Tesla T4, Penguncian Kandidat Validation Macro-F1, dan Pengujian Terkunci",
            ha="center", va="center", fontsize=8.8, style="italic", color="#475569")

    _rect(ax, 0.015, 0.24, 0.425, 0.59, "", fc="#F8FAFC", ec="#94A3B8", lw=0.95, ls="--")
    ax.text(0.03, 0.795, "TAHAP II: PELATIHAN KOMPARATIF (GPU T4)",
            ha="left", va="center", fontsize=8.3, fontweight="bold", color="#1E3A5F")

    _rect(ax, 0.46, 0.24, 0.525, 0.59, "", fc="#F8FAFC", ec="#94A3B8", lw=0.95, ls="--")
    ax.text(0.475, 0.795, "TAHAP III & IV: SELEKSI, EVALUASI, & RELEASE",
            ha="left", va="center", fontsize=8.3, fontweight="bold", color="#1E3A5F")

    # Model B & Model A parallel training boxes
    _rect(ax, 0.035, 0.535, 0.385, 0.215,
          "Model B: EfficientNetV2B2 (Transfer Learning)",
          "Bobot ImageNet-1k (8.783.464 params | 45,15 MB)\nFase 1: Head (10 ep, LR 1e-3) | Fase 2: FT Top-30 (20 ep, 1e-5)",
          fc="#FFFFFF", ec="#0F766E", tc="#0F766E", lw=1.3, fs_t=9.0, fs_b=8.0)

    _rect(ax, 0.035, 0.275, 0.385, 0.215,
          "Model A: Custom CNN (Baseline Scratch)",
          "3-Blok Conv2D (111.722 params | 1,36 MB | He Init)\nAdam LR 1e-3 | EarlyStopping Berhenti di Epoch 9",
          fc="#FFFFFF", ec="#9A3412", tc="#9A3412", lw=1.3, fs_t=9.0, fs_b=8.0)

    # Converge into Selection Diamond
    _diamond(ax, 0.545, 0.51, 0.145, 0.27,
             "Seleksi Model\nmax(val_macro_f1)\nB2: 0,6250\nCNN: 0,1266",
             fc="#FFFFFF", ec="#1E3A5F", lw=1.25, fs=7.8)

    _ortho_line(ax, [(0.42, 0.6425), (0.445, 0.6425), (0.445, 0.51), (0.4725, 0.51)], lw=1.2, arrow_end=True)
    _ortho_line(ax, [(0.42, 0.3825), (0.445, 0.3825), (0.445, 0.51)], lw=1.2, arrow_end=False)

    # Locked Test Evaluation
    _rect(ax, 0.645, 0.375, 0.15, 0.27,
          "Uji Test Terkunci",
          "N = 7.262 Unseen\nB2: 69,43% | F1 62,58%\nCNN: 36,59% | 12,69%",
          fc="#FFFFFF", ec="#1E3A5F", tc="#1E3A5F", lw=1.25, fs_t=8.6, fs_b=7.7)
    _arrow(ax, 0.6175, 0.51, 0.645, 0.51, lw=1.25)

    # Release Capsule
    _rect(ax, 0.82, 0.375, 0.155, 0.27,
          "Selesai / Release",
          "model.keras (45,15 MB)\nParity Diff = 0,0\nDemo CLI & Web App",
          fc="#FFFFFF", ec="#0F766E", tc="#0F766E", lw=1.35, r=0.045, fs_t=8.6, fs_b=7.6)
    _arrow(ax, 0.795, 0.51, 0.82, 0.51, lw=1.25)

    # Guard input from Stage I directly into Locked Test Evaluation (bottom route)
    _ortho_line(ax, [(0.23, 0.155), (0.72, 0.155), (0.72, 0.375)],
                color="#991B1B", lw=1.2, ls="--", arrow_end=True)
    ax.text(0.45, 0.155, "Himpunan Uji Terkunci dari Tahap I (7.262 Citra) — Masuk Hanya Sekali Saat Pengujian Final",
            ha="center", va="center", fontsize=8.0, fontweight="bold", color="#991B1B",
            bbox=dict(boxstyle="square,pad=0.22", fc="#FEF2F2", ec="#DC2626", lw=0.8), zorder=6)

    ax.text(0.5, 0.055,
            "Keterangan Simbol:   Kapsul = Release Akhir   |   Persegi Panjang = Proses Training & Uji   |   Belah Ketupat = Keputusan Seleksi",
            ha="center", va="center", fontsize=8.1, color="#334155")

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close()


def _draw_arch_stack(ax, x, w, shp_x, ys, h, blocks):
    """Shared vertical layer-stack renderer for single-model architecture diagrams."""
    ax.text(shp_x, max(ys) + h + 0.032, "Output Shape", ha="center", va="center",
            fontsize=8.6, fontweight="bold", style="italic", color="#475569")
    for idx, (t, b, fc, ec, ls, shp) in enumerate(blocks):
        yb = ys[idx]
        _rect(ax, x, yb, w, h, t, b, fc=fc, ec=ec, tc=ec, lw=1.2, ls=ls, fs_t=9.4, fs_b=8.3)
        ax.text(shp_x, yb + h / 2, shp, ha="center", va="center",
                fontsize=8.7, fontweight="bold", color="#1E293B")
        if idx < len(blocks) - 1:
            _arrow(ax, x + w / 2, yb, x + w / 2, ys[idx + 1] + h, color="#334155", lw=1.2)


def _draw_arch_legend(ax):
    """Shared bottom legend strip for single-model architecture diagrams."""
    _rect(ax, 0.03, 0.015, 0.94, 0.068, "", fc="#FFFFFF", ec="#CBD5E1", lw=0.9)
    _rect(ax, 0.05, 0.031, 0.032, 0.036, "", fc="#FFF7ED", ec="#0F766E", lw=1.2, ls="-")
    ax.text(0.092, 0.049, "Garis Penuh = Trainable (Bobot Diperbarui)", ha="left", va="center", fontsize=8.2, color="#1E293B")
    _rect(ax, 0.41, 0.031, 0.032, 0.036, "", fc="#F1F5F9", ec="#64748B", lw=1.2, ls="--")
    ax.text(0.452, 0.049, "Garis Putus = Frozen (Bobot Dikunci)", ha="left", va="center", fontsize=8.2, color="#1E293B")
    _rect(ax, 0.72, 0.031, 0.032, 0.036, "", fc="#FFFFFF", ec="#475569", lw=1.2, ls=":")
    ax.text(0.762, 0.049, "Garis Titik = Khusus Saat Train", ha="left", va="center", fontsize=8.2, color="#1E293B")


def generate_architecture_custom_cnn(out_path: Path):
    """Dedicated large-scale A4 diagram for Model A (Custom CNN from Scratch)."""
    _configure_academic_rc()
    fig, ax = plt.subplots(figsize=(8.2, 5.2), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.962, "Arsitektur Model A: Custom CNN From Scratch (Baseline)",
            ha="center", va="center", fontsize=12.2, fontweight="bold", color="#7C2D12")
    ax.text(0.5, 0.922, "111.722 Parameter Total (111.274 Trainable)  |  Ukuran Bobot: 1,36 MB  |  Inisialisasi He Normal",
            ha="center", va="center", fontsize=9.0, style="italic", color="#475569")

    _rect(ax, 0.03, 0.10, 0.94, 0.79, "", fc="#FAFAFA", ec="#9A3412", lw=1.25)
    blocks_a = [
        ("Input & Training Augmentation", "Input RGB float32 [0, 255] + RandomFlip / Rot / Zoom / Contrast", "#FFFFFF", "#475569", ":", "(260 × 260 × 3)"),
        ("Normalisasi Internal", "Rescaling(1.0 / 255.0)  →  rentang nilai [0,0, 1,0]", "#FFFFFF", "#1E3A5F", "-", "(260 × 260 × 3)"),
        ("Blok Konvolusi 1   [992 params]", "Conv2D(32, 3×3, same, no-bias) + BatchNorm + ReLU + MaxPool(2×2)", "#FFF7ED", "#9A3412", "-", "(130 × 130 × 32)"),
        ("Blok Konvolusi 2   [18.688 params]", "Conv2D(64, 3×3, same, no-bias) + BatchNorm + ReLU + MaxPool(2×2)", "#FFF7ED", "#9A3412", "-", "(65 × 65 × 64)"),
        ("Blok Konvolusi 3   [74.240 params]", "Conv2D(128, 3×3, same, no-bias) + BatchNorm + ReLU + MaxPool(2×2)", "#FFF7ED", "#9A3412", "-", "(32 × 32 × 128)"),
        ("Agregasi Fitur & Dense   [16.512 params]", "GlobalAveragePooling2D  →  Dense(128, ReLU)  →  Dropout(0,3)", "#F1F5F9", "#1E3A5F", "-", "(128)"),
        ("Output Layer   [1.290 params]", "Dense(10, Softmax, float32)  |  Adam LR = 1e-3  |  Sparse Cat. CE", "#FEF2F2", "#991B1B", "-", "(10 Kelas)"),
    ]
    ys = [0.765 - i * 0.105 for i in range(7)]
    _draw_arch_stack(ax, x=0.055, w=0.66, shp_x=0.84, ys=ys, h=0.072, blocks=blocks_a)
    _draw_arch_legend(ax)

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close()


def generate_architecture_efficientnetv2b2(out_path: Path):
    """Dedicated large-scale A4 diagram for Model B (EfficientNetV2B2 Transfer Learning)."""
    _configure_academic_rc()
    fig, ax = plt.subplots(figsize=(8.2, 5.4), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.962, "Arsitektur Model B: EfficientNetV2B2 Transfer Learning (Model Terpilih)",
            ha="center", va="center", fontsize=12.0, fontweight="bold", color="#065F46")
    ax.text(0.5, 0.922, "8.783.464 Parameter Total  |  Ukuran Bobot: 45,15 MB  |  Pretrained ImageNet-1k + Fine-Tuning Top-30",
            ha="center", va="center", fontsize=9.0, style="italic", color="#475569")

    _rect(ax, 0.03, 0.10, 0.94, 0.79, "", fc="#FAFAFA", ec="#0F766E", lw=1.25)

    # Backbone wrapper around blocks 1..3 (placed strictly left of central arrow x=0.385)
    _rect(ax, 0.045, 0.365, 0.68, 0.372, "", fc="#FFFFFF", ec="#0F766E", lw=1.05, ls="-.")
    ax.text(0.06, 0.712, "Backbone EfficientNetV2B2\n(349 Layer | 8.769.374 Params)",
            ha="left", va="center", fontsize=8.0, fontweight="bold", style="italic", color="#0F766E", linespacing=1.18, zorder=5)

    blocks_b = [
        ("Input & Training Augmentation", "Input RGB float32 [0, 255] + RandomFlip / Rot / Zoom / Contrast", "#FFFFFF", "#475569", ":", "(260 × 260 × 3)"),
        ("Pre-processing & Stage Awal (Frozen)", "include_preprocessing=True + Blok Fused-MBConv (ImageNet-1k Frozen)", "#F1F5F9", "#64748B", "--", "(260×260×3 → mid)"),
        ("Backbone Tengah (Frozen)", "Blok MBConv + Squeeze-and-Excitation (319 lapisan bawah tetap beku)", "#F1F5F9", "#64748B", "--", "(17 × 17 × N)"),
        ("Top-30 Layers Backbone   [Fine-Tuning]", "Fase 1: Frozen (10 ep)  |  Fase 2: Top 30 Layer Unfrozen (BN Frozen)", "#ECFDF5", "#0F766E", "-", "(9 × 9 × 1408)"),
        ("Feature Aggregation & Regularisasi", "GlobalAveragePooling2D (1.408 fitur)  →  Dropout(0,3)", "#F1F5F9", "#1E3A5F", "-", "(1408)"),
        ("Output Layer   [14.090 params]", "Dense(10, Softmax, float32)  |  Fase 1 LR=1e-3  →  Fase 2 LR=1e-5", "#ECFDF5", "#065F46", "-", "(10 Kelas)"),
    ]
    yb_coords = [0.770, 0.605, 0.492, 0.378, 0.245, 0.125]
    _draw_arch_stack(ax, x=0.06, w=0.65, shp_x=0.84, ys=yb_coords, h=0.077, blocks=blocks_b)
    _draw_arch_legend(ax)

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close()


def generate_all_diagrams():
    generate_system_flowchart(FIG_DIR / "system_flowchart.png")
    generate_system_flowchart_part1(FIG_DIR / "system_flowchart_part1.png")
    generate_system_flowchart_part2(FIG_DIR / "system_flowchart_part2.png")
    generate_architecture_diagram(FIG_DIR / "architecture_diagram.png")
    generate_architecture_custom_cnn(FIG_DIR / "architecture_custom_cnn.png")
    generate_architecture_efficientnetv2b2(FIG_DIR / "architecture_efficientnetv2b2.png")
    generate_preprocessing_samples(FIG_DIR / "preprocessing_samples.png")
    generate_prediction_examples(FIG_DIR / "prediction_examples.png")
    print("[OK] Generated all IEEE-style & A4-readable split diagrams in", FIG_DIR)


if __name__ == "__main__":
    generate_all_diagrams()
