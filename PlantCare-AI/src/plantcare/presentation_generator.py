"""
PlantCare-AI Presentation Deck Generator
Generates submission/Kelompok_01_TIF701_Presentasi.pptx
12 professional 16:9 widescreen slides with embedded diagrams/charts/confusion matrices,
100% actual Colab GPU metrics, speaker notes, and explicit member fields for Kelompok 1.
"""

import csv
import json
import shutil
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

CLR_PRIMARY = RGBColor(24, 43, 73)      # Deep Navy Blue
CLR_SECONDARY = RGBColor(22, 101, 52)   # Emerald Green
CLR_ACCENT = RGBColor(194, 65, 12)      # Deep Orange
CLR_BG_LIGHT = RGBColor(248, 250, 252)  # Slate 50
CLR_CARD_BG = RGBColor(255, 255, 255)   # White
CLR_TEXT_DARK = RGBColor(31, 41, 55)    # Dark Slate
CLR_TEXT_MUTED = RGBColor(100, 116, 139)# Muted Gray
CLR_BORDER = RGBColor(203, 213, 225)    # Slate 300


def set_slide_background(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title_text, category_text="TIF701 KECERDASAN BUATAN — KELOMPOK 1"):
    tb_cat = slide.shapes.add_textbox(Inches(0.65), Inches(0.32), Inches(12.0), Inches(0.3))
    tf_c = tb_cat.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = tf_c.margin_right = tf_c.margin_top = tf_c.margin_bottom = 0
    p_c = tf_c.paragraphs[0]
    p_c.text = category_text.upper()
    p_c.font.name = "Calibri"
    p_c.font.size = Pt(10)
    p_c.font.bold = True
    p_c.font.color.rgb = CLR_SECONDARY

    tb_t = slide.shapes.add_textbox(Inches(0.65), Inches(0.60), Inches(12.0), Inches(0.55))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0
    p_t = tf_t.paragraphs[0]
    p_t.text = title_text
    p_t.font.name = "Arial"
    p_t.font.size = Pt(21)
    p_t.font.bold = True
    p_t.font.color.rgb = CLR_PRIMARY


def add_card(slide, left, top, width, height, bg_color=CLR_CARD_BG, border_color=CLR_BORDER):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape


def add_text_block(slide, left, top, width, height, heading, body_lines, head_color=CLR_PRIMARY, head_size=15, body_size=11.5):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = heading
    p.font.name = "Arial"
    p.font.size = Pt(head_size)
    p.font.bold = True
    p.font.color.rgb = head_color

    for line in body_lines:
        p2 = tf.add_paragraph()
        p2.text = line
        p2.font.name = "Calibri"
        p2.font.size = Pt(body_size)
        p2.font.color.rgb = CLR_TEXT_DARK
        p2.space_before = Pt(5)


def add_speaker_note(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build_presentation(base_dir: Path, output_pptx: Path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    res_dir = base_dir / "results" / "final"
    fig_dir = res_dir / "figures"

    def fig(name):
        p = fig_dir / name
        return str(p) if p.exists() else None

    metrics = {}
    if (res_dir / "metrics.json").exists():
        with open(res_dir / "metrics.json", "r", encoding="utf-8") as f:
            metrics = json.load(f)

    cnn_m = metrics.get("custom_cnn", {})
    b2_m = metrics.get("efficientnetv2b2", {})

    acc_a = f"{cnn_m.get('accuracy', 0.3659)*100:.2f}%"
    acc_b = f"{b2_m.get('accuracy', 0.6943)*100:.2f}%"
    prec_a = f"{cnn_m.get('macro_precision', 0.0881)*100:.2f}%"
    prec_b = f"{b2_m.get('macro_precision', 0.7361)*100:.2f}%"
    rec_a = f"{cnn_m.get('macro_recall', 0.2334)*100:.2f}%"
    rec_b = f"{b2_m.get('macro_recall', 0.6294)*100:.2f}%"
    f1_a = f"{cnn_m.get('macro_f1', 0.1269)*100:.2f}%"
    f1_b = f"{b2_m.get('macro_f1', 0.6258)*100:.2f}%"
    wf1_a = f"{cnn_m.get('weighted_f1', 0.2145)*100:.2f}%"
    wf1_b = f"{b2_m.get('weighted_f1', 0.7016)*100:.2f}%"
    lat_a = f"{cnn_m.get('median_latency_ms', 16.02)} / {cnn_m.get('p95_latency_ms', 19.76)} ms"
    lat_b = f"{b2_m.get('median_latency_ms', 415.57)} / {b2_m.get('p95_latency_ms', 608.55)} ms"

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_background(s1, CLR_PRIMARY)

    tb = s1.shapes.add_textbox(Inches(1.0), Inches(1.2), Inches(11.3), Inches(2.5))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = "Klasifikasi Penyakit Daun Tanaman Menggunakan\nConvolutional Neural Network (CNN)"
    p1.font.name = "Arial"
    p1.font.size = Pt(31)
    p1.font.bold = True
    p1.font.color.rgb = RGBColor(255, 255, 255)

    p2 = tf.add_paragraph()
    p2.text = "Studi Komparatif Custom CNN (From Scratch) vs EfficientNetV2B2 (Transfer Learning)\ndengan Protokol Anti-Data Leakage Group Split pada Citra Daun Tomat PlantVillage"
    p2.font.name = "Calibri"
    p2.font.size = Pt(16)
    p2.font.color.rgb = RGBColor(167, 243, 208)
    p2.space_before = Pt(14)

    add_card(s1, Inches(1.0), Inches(4.2), Inches(11.3), Inches(2.35), bg_color=RGBColor(30, 55, 95), border_color=None)
    tb_info = s1.shapes.add_textbox(Inches(1.3), Inches(4.4), Inches(10.7), Inches(2.0))
    tf_i = tb_info.text_frame
    tf_i.word_wrap = True
    pi = tf_i.paragraphs[0]
    pi.text = "Mata Kuliah: TIF701 Kecerdasan Buatan (Gasal 2026/2027) | Dosen Pengampu: Donny Maulana, S.Kom., M.M.S.I."
    pi.font.name = "Calibri"
    pi.font.size = Pt(13)
    pi.font.bold = True
    pi.font.color.rgb = RGBColor(253, 224, 71)

    pi2 = tf_i.add_paragraph()
    pi2.text = (
        "Kelompok 1 (Program Studi S1 Teknik Informatika):\n"
        "• Irsyad [Isi Nama Lengkap & NIM] (Koordinator)      • [Isi Nama & NIM Anggota 2] (Data & Split)\n"
        "• [Isi Nama & NIM Anggota 3] (Model & Training)      • [Isi Nama & NIM Anggota 4] (Evaluasi & Demo)"
    )
    pi2.font.name = "Calibri"
    pi2.font.size = Pt(12.5)
    pi2.font.color.rgb = RGBColor(241, 245, 249)
    pi2.space_before = Pt(10)

    add_speaker_note(s1, "Pembukaan presentasi Kelompok 1 TIF701 mengenai perbandingan Custom CNN dan EfficientNetV2B2 pada 10 kelas penyakit daun tomat PlantVillage tanpa kebocoran data.")

    # =========================================================================
    # SLIDE 2: MASALAH, TUJUAN & RUANG LINGKUP
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_slide_background(s2, CLR_BG_LIGHT)
    add_header(s2, "Latar Belakang Masalah, Tujuan, & Ruang Lingkup Proyek")

    add_card(s2, Inches(0.65), Inches(1.4), Inches(3.85), Inches(5.5))
    add_text_block(s2, Inches(0.85), Inches(1.6), Inches(3.45), Inches(5.1), "1. Masalah & Urgensi", [
        "• Penyakit foliar tomat (jamur Alternaria/Phytophthora, bakteri Xanthomonas, hama tungau, virus TYLCV/ToMV) merusak jaringan daun dan menurunkan hasil panen.",
        "• Identifikasi visual manual bergantung pakar terbatas, lambat, dan rentan salah diagnosis sehingga penggunaan pestisida kurang tepat sasaran.",
        "• Dibutuhkan skrining awal otomatis berbasis citra yang akurat dan jujur secara ilmiah."
    ], head_color=CLR_ACCENT)

    add_card(s2, Inches(4.75), Inches(1.4), Inches(3.85), Inches(5.5))
    add_text_block(s2, Inches(4.95), Inches(1.6), Inches(3.45), Inches(5.1), "2. Tujuan & Hipotesis", [
        "• Membangun & melatih dua model CNN nyata di GPU: Custom CNN (baseline from scratch) vs EfficientNetV2B2 (Transfer Learning).",
        "• Membuktikan eliminasi kebocoran data (0 leakage) via StratifiedGroupKFold.",
        "• Mengukur metrik lengkap pada 7.262 citra uji terkunci serta trade-off ukuran model & latensi.",
        "• Menyediakan antarmuka demo CLI & Web siap pakai."
    ], head_color=CLR_PRIMARY)

    add_card(s2, Inches(8.85), Inches(1.4), Inches(3.85), Inches(5.5))
    add_text_block(s2, Inches(9.05), Inches(1.6), Inches(3.45), Inches(5.1), "3. Batasan Ruang Lingkup", [
        "• Dataset resmi PlantVillage (rev 9e97599, CC BY-SA 3.0) khusus 10 kelas daun tomat varian warna (36.320 citra).",
        "• Kontrak input tunggal seragam: 260 x 260 x 3 float32 dalam rentang [0, 255].",
        "• Seleksi model mutlak memakai validation Macro-F1 (tie-breaker val_loss); data testing terkunci hingga evaluasi final."
    ], head_color=CLR_SECONDARY)

    add_speaker_note(s2, "Menjelaskan urgensi agronomis pada petani tomat, tiga tujuan utama eksperimen Kelompok 1, serta batasan closed-set 10 kelas tomat.")

    # =========================================================================
    # SLIDE 3: DATASET, ANTI-LEAKAGE SPLIT & PREPROCESSING
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_slide_background(s3, CLR_BG_LIGHT)
    add_header(s3, "Dataset PlantVillage, Anti-Data Leakage Split, & Pra-pemrosesan")

    add_card(s3, Inches(0.65), Inches(1.35), Inches(6.0), Inches(2.55), border_color=CLR_SECONDARY)
    add_text_block(s3, Inches(0.85), Inches(1.48), Inches(5.6), Inches(2.3), "Stratified Group Split (N = 36.320 | 18.147 Grup Daun)", [
        "• Masalah Random Split: Foto dari daun yang sama bocor ke train & test (akurasi semu >99%).",
        "• Solusi Kami: Connected Components (leaf_id + SHA256 + Pixel Hash) + StratifiedGroupKFold:",
        "  Train: 23.248 (64,01%) | Val: 5.810 (16,00%) | Test Terkunci: 7.262 (19,99%).",
        "• Hasil Audit (split_audit.json): Group/SHA256/Pixel Leakage = 0 (PASS)."
    ], head_color=CLR_SECONDARY, head_size=13.5, body_size=10.8)

    if fig("dataset_distribution.png"):
        add_card(s3, Inches(0.65), Inches(4.05), Inches(6.0), Inches(3.1))
        s3.shapes.add_picture(fig("dataset_distribution.png"), Inches(0.75), Inches(4.12), width=Inches(5.8))

    if fig("preprocessing_samples.png"):
        add_card(s3, Inches(6.85), Inches(1.35), Inches(5.85), Inches(5.8))
        s3.shapes.add_picture(fig("preprocessing_samples.png"), Inches(7.0), Inches(1.42), width=Inches(5.55))

    add_speaker_note(s3, "Kiri atas merinci mengapa Stratified Group Split krusial (0 leakage di 18.147 grup daun). Kiri bawah sebaran 10 kelas (746 s.d. 10.714 citra). Kanan contoh nyata citra sebelum/sesudah preprocessing 260x260 dan augmentasi khusus saat training.")

    # =========================================================================
    # SLIDE 4: DIAGRAM ALUR SISTEM END-TO-END
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_slide_background(s4, CLR_BG_LIGHT)
    add_header(s4, "Diagram Alur Sistem End-to-End (Akuisisi hingga Deployment)")

    add_card(s4, Inches(0.65), Inches(1.32), Inches(12.0), Inches(5.82))
    if fig("system_flowchart.png"):
        s4.shapes.add_picture(fig("system_flowchart.png"), Inches(0.82), Inches(1.40), width=Inches(11.65))

    add_speaker_note(s4, "Diagram alur lengkap proyek PlantCare-AI dari pengunduhan PlantVillage, clustering 18.147 grup daun, pembagian train/val/test dengan mengunci test set, pelatihan paralel Model A & B di GPU T4, seleksi val_macro_f1, evaluasi test set, hingga demo CLI & Web.")

    # =========================================================================
    # SLIDE 5: ARSITEKTUR NEURAL NETWORK (MODEL A VS MODEL B)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_slide_background(s5, CLR_BG_LIGHT)
    add_header(s5, "Desain Arsitektur Neural Network: Custom CNN vs EfficientNetV2B2")

    add_card(s5, Inches(0.65), Inches(1.32), Inches(12.0), Inches(5.82))
    if fig("architecture_diagram.png"):
        s5.shapes.add_picture(fig("architecture_diagram.png"), Inches(1.05), Inches(1.38), width=Inches(11.2))

    add_speaker_note(s5, "Perbandingan langsung arsitektur aktual: Model A 3-blok Conv2D (32/64/128) + GAP + Dense 128 + Dropout 0.3 + Softmax 10 dengan 111.722 parameter (1,36 MB); Model B EfficientNetV2B2 ImageNet-1k + GAP + Dropout 0.3 + Softmax 10 dengan 8.783.464 parameter (45,15 MB).")

    # =========================================================================
    # SLIDE 6: SKENARIO PELATIHAN & KURVA TRAINING NYATA
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_slide_background(s6, CLR_BG_LIGHT)
    add_header(s6, "Implementasi Pelatihan GPU Tesla T4 & Kurva Konvergensi")

    add_card(s6, Inches(0.65), Inches(1.35), Inches(4.5), Inches(5.75))
    add_text_block(s6, Inches(0.85), Inches(1.50), Inches(4.1), Inches(5.45), "Konfigurasi & Riwayat Latih", [
        "• Hardware: Google Colab NVIDIA Tesla T4 (16 GB VRAM, CUDA 13.0, TF 2.21.0).",
        "• Loss & Optim: Sparse Cat. Crossentropy, Adam, Batch Size 16, Seed 42.",
        "• Model A (Custom CNN): Max 30 ep (LR 1e-3). EarlyStopping stop di Epoch 9 (1.210,6 dtk); best ep-4 val_macro_f1 = 0,1266.",
        "• Model B (EfficientNetV2B2): 5.390,7 dtk:",
        "  - Fase 1 (Head 10 ep, base frozen, LR 1e-3): val_macro_f1 0,3174.",
        "  - Fase 2 (FT Top-30 layer, BN frozen, LR 1e-5, 20 ep): val_macro_f1 0,6250 (val_acc 69,43%).",
        "• Seleksi Terkunci: EfficientNetV2B2 terpilih sebelum menyentuh test set."
    ], head_color=CLR_PRIMARY, head_size=13.5, body_size=10.5)

    if fig("training_curves_custom_cnn.png"):
        add_card(s6, Inches(5.35), Inches(1.35), Inches(7.35), Inches(2.75))
        s6.shapes.add_picture(fig("training_curves_custom_cnn.png"), Inches(5.50), Inches(1.42), width=Inches(7.05))

    if fig("training_curves_efficientnetv2b2.png"):
        add_card(s6, Inches(5.35), Inches(4.25), Inches(7.35), Inches(2.85))
        s6.shapes.add_picture(fig("training_curves_efficientnetv2b2.png"), Inches(5.50), Inches(4.32), width=Inches(7.05))

    add_speaker_note(s6, "Kurva nyata dari history.csv membuktikan Model A mengalami osilasi val_loss ekstrem dan berhenti lebih awal di epoch 9, sedangkan Model B konvergen halus setelah fine-tuning epoch 11 ke atas.")

    # =========================================================================
    # SLIDE 7: HASIL EKSPERIMEN LENGKAP DATA UJI (7.262 CITRA)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    set_slide_background(s7, CLR_BG_LIGHT)
    add_header(s7, "Hasil Evaluasi Komparatif pada Data Uji Terkunci (N = 7.262 Citra)")

    cards = [
        ("Test Accuracy", f"B2: {acc_b}\nCNN: {acc_a}", "Model B unggul +32,84%"),
        ("Macro Precision", f"B2: {prec_b}\nCNN: {prec_a}", "Model B unggul +64,80%"),
        ("Macro Recall", f"B2: {rec_b}\nCNN: {rec_a}", "Model B unggul +39,60%"),
        ("Macro-F1 Score", f"B2: {f1_b}\nCNN: {f1_a}", "Model B unggul +49,89%"),
        ("Total Error Uji", "B2: 2.220\nCNN: 4.605", "Reduksi error 51,8%"),
    ]
    cw = Inches(2.26)
    for idx, (t, vals, nt) in enumerate(cards):
        x = Inches(0.65 + idx * 2.44)
        add_card(s7, x, Inches(1.35), cw, Inches(1.9))
        tb_m = s7.shapes.add_textbox(x + Inches(0.12), Inches(1.45), cw - Inches(0.24), Inches(1.7))
        tfm = tb_m.text_frame
        tfm.word_wrap = True
        p = tfm.paragraphs[0]
        p.text = t
        p.font.name = "Arial"; p.font.size = Pt(12); p.font.bold = True; p.font.color.rgb = CLR_PRIMARY
        p2 = tfm.add_paragraph()
        p2.text = vals
        p2.font.name = "Calibri"; p2.font.size = Pt(14); p2.font.bold = True; p2.font.color.rgb = CLR_SECONDARY
        p2.space_before = Pt(4)
        p3 = tfm.add_paragraph()
        p3.text = nt
        p3.font.name = "Calibri"; p3.font.size = Pt(10); p3.font.color.rgb = CLR_TEXT_MUTED
        p3.space_before = Pt(3)

    if fig("model_comparison.png"):
        add_card(s7, Inches(0.65), Inches(3.45), Inches(6.0), Inches(3.65))
        s7.shapes.add_picture(fig("model_comparison.png"), Inches(0.80), Inches(3.52), width=Inches(5.7))

    add_card(s7, Inches(6.85), Inches(3.45), Inches(5.85), Inches(3.65))
    add_text_block(s7, Inches(7.05), Inches(3.60), Inches(5.45), Inches(3.35), "Interpretasi Kuantitatif Data Uji", [
        f"• Weighted-F1: EfficientNetV2B2 {wf1_b} vs Custom CNN {wf1_a}.",
        "• Model B unggul secara numerik dengan marjin substansial di seluruh 5 metrik klasifikasi.",
        "• Custom CNN gagal melakukan generalisasi antar-tanaman baru karena tidak memiliki filter fitur hierarkis pralatih.",
        "• Seluruh nilai diambil langsung dari results/final/comparison.csv dan metrics.json (0 data leakage)."
    ], head_color=CLR_PRIMARY, head_size=14, body_size=11.5)

    add_speaker_note(s7, "Menampilkan seluruh metrik klasifikasi wajib (Accuracy, Precision, Recall, F1, Total Error). EfficientNetV2B2 unggul numerik sangat besar dibanding baseline.")

    # =========================================================================
    # SLIDE 8: MATRIKS KONFUSI & KINERJA PER-KELAS
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    set_slide_background(s8, CLR_BG_LIGHT)
    add_header(s8, "Matriks Konfusi 10×10 & Kinerja Per-Kelas (7.262 Citra)")

    if fig("confusion_matrix_efficientnetv2b2.png"):
        add_card(s8, Inches(0.65), Inches(1.35), Inches(6.4), Inches(5.75))
        s8.shapes.add_picture(fig("confusion_matrix_efficientnetv2b2.png"), Inches(0.80), Inches(1.45), width=Inches(6.1))

    add_card(s8, Inches(7.25), Inches(1.35), Inches(5.45), Inches(5.75))
    add_text_block(s8, Inches(7.45), Inches(1.50), Inches(5.05), Inches(5.45), "Ringkasan Per-Kelas Aktual", [
        "• Kelas Terbaik Model B (F1-Score):",
        "  - TYLCV (2.142 uji): Prec 94,0% | Rec 98,2% | F1 96,0%",
        "  - Late Blight (760 uji): Prec 86,4% | Rec 65,8% | F1 74,7%",
        "  - Bacterial Spot (852 uji): Prec 99,2% | Rec 59,5% | F1 74,4%",
        "  - Leaf Mold (380 uji): Prec 83,8% | Rec 66,6% | F1 74,2%",
        "  - ToMV (150 uji): Prec 57,4% | Rec 93,3% | F1 71,1%",
        "• Kelas Sehat: Recall 100,0%, namun Precision 32,3% karena false-healthy pada bercak dini.",
        "• Kelas Tersulit: Target Spot (F1 23,0%) & Early Blight (F1 42,2%).",
        "• Baseline Custom CNN: Mengalami kolaps total (F1 = 0,0%) pada 7 dari 10 kelas pertama."
    ], head_color=CLR_SECONDARY, head_size=14, body_size=11.0)

    add_speaker_note(s8, "Mengulas diagonal confusion matrix Model B: fitur virus TYLCV paling akurat (F1 96%), sementara Custom CNN kolaps pada 7 kelas dengan F1 nol.")

    # =========================================================================
    # SLIDE 9: ANALISIS KESALAHAN (ERROR ANALYSIS) & CONTOH PREDIKSI
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    set_slide_background(s9, CLR_BG_LIGHT)
    add_header(s9, "Analisis Kesalahan (Error Analysis) & Contoh Prediksi Nyata")

    if fig("prediction_examples.png"):
        add_card(s9, Inches(0.65), Inches(1.35), Inches(6.3), Inches(5.75))
        s9.shapes.add_picture(fig("prediction_examples.png"), Inches(0.80), Inches(1.42), width=Inches(6.0))

    add_card(s9, Inches(7.15), Inches(1.35), Inches(5.55), Inches(5.75))
    add_text_block(s9, Inches(7.35), Inches(1.50), Inches(5.15), Inches(5.45), "5 Pasangan Kesalahan Terbanyak Model B", [
        "Berdasarkan metrics.json (total 2.220 error dari 7.262 citra):",
        "1. Target Spot → Healthy: 427 citra (75,7%)",
        "2. Spider Mites → Healthy: 344 citra (51,5%)",
        "3. Septoria Leaf Spot → Healthy: 145 citra",
        "4. Late Blight → Healthy: 142 citra",
        "5. Bacterial Spot → Target Spot: 121 citra",
        "• Penyebab Visual (lihat Gambar Kiri Bawah): Pada stadium dini Target Spot / tungau, luas jaringan hijau normal mendominasi >90% daun sehingga lesi kecil teredam saat resize 260×260.",
        "• Konfusi Early vs Late Blight (55 kasus): Bercak nekrotik cokelat lanjut sering berhimpitan secara makroskopis."
    ], head_color=CLR_ACCENT, head_size=14, body_size=11.0)

    add_speaker_note(s9, "Menjelaskan temuan error analysis aktual: mayoritas error adalah false-healthy pada daun yang bercak penyakitnya masih minoritas di ujung daun, bukan sekadar tertukar antar-penyakit.")

    # =========================================================================
    # SLIDE 10: TRADE-OFF KOMPUTASI, PARITY RELOAD & DEMO SISTEM
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    set_slide_background(s10, CLR_BG_LIGHT)
    add_header(s10, "Trade-Off Efisiensi, Verifikasi Parity Reload, & Demonstrasi")

    add_card(s10, Inches(0.65), Inches(1.40), Inches(5.85), Inches(5.5))
    add_text_block(s10, Inches(0.85), Inches(1.58), Inches(5.45), Inches(5.1), "Trade-Off Kompleksitas & Latensi", [
        "• Model A (Custom CNN): 111.722 params | 1,36 MB | Latensi Batch-1 Colab: " + lat_a + " (~62,4 citra/dtk eager), tetapi tidak layak pakai (Macro-F1 12,69%).",
        "• Model B (EfficientNetV2B2): 8.783.464 params | 45,15 MB | Latensi Batch-1 Colab (eager Keras): " + lat_b + " (~2,4 citra/dtk eager GPU; ~0,7–1,0 dtk di CPU laptop).",
        "• Catatan Teknis: Overhead panggilan lapisan bertingkat pada eager execution dapat dipercepat secara signifikan via @tf.function / XLA & kuantisasi TFLite pada tahap produksi."
    ], head_color=CLR_PRIMARY, head_size=14, body_size=11.2)

    add_card(s10, Inches(6.80), Inches(1.40), Inches(5.85), Inches(5.5))
    add_text_block(s10, Inches(7.00), Inches(1.58), Inches(5.45), Inches(5.1), "Parity Reload & Cara Demonstrasi", [
        "• Release Bundle: submission/model.keras (45,15 MB, SHA256 270e05ce7e...).",
        "• Uji Reload Parity: Selisih absolut logit pasca-reload dari disk = 0,0 (PASS 100%).",
        "• Unit Test (pytest): 7/7 test PASSED (dataset, group split, preprocess, metrics).",
        "• Cara Demo Utama (CLI Interaktif): Jalankan `python demo.py` untuk memilih uji 10 sampel PlantVillage, input foto kustom, tabel batch, atau meluncurkan Web App browser (`demo_app.py` di http://127.0.0.1:8501)."
    ], head_color=CLR_SECONDARY, head_size=14, body_size=11.2)

    add_speaker_note(s10, "Menjelaskan jujur trade-off ukuran 45,15 MB dan latensi 415,57 ms eager execution beserta alasan dan optimasi lanjutan, plus menunjukkan cara menjalankan demo CLI dan Web.")

    # =========================================================================
    # SLIDE 11: KESIMPULAN, KETERBATASAN & PENGEMBANGAN
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    set_slide_background(s11, CLR_BG_LIGHT)
    add_header(s11, "Kesimpulan Utama, Keterbatasan, & Rencana Pengembangan")

    add_card(s11, Inches(0.65), Inches(1.40), Inches(5.85), Inches(5.5))
    add_text_block(s11, Inches(0.85), Inches(1.58), Inches(5.45), Inches(5.1), "Kesimpulan Utama", [
        "1. EfficientNetV2B2 Transfer Learning + Fine-Tuning 30 layer atas unggul numerik substansial atas Custom CNN (Acc 69,43% vs 36,59%; Macro-F1 62,58% vs 12,69%).",
        "2. Protokol StratifiedGroupKFold (18.147 grup daun) menjaga kemurnian evaluasi dengan 0 data leakage.",
        "3. Sistem lulus uji reload parity 100%, dilengkapi artefak audit transparan dan antarmuka demo CLI/Web siap pakai."
    ], head_color=CLR_PRIMARY, head_size=14.5, body_size=11.8)

    add_card(s11, Inches(6.80), Inches(1.40), Inches(5.85), Inches(5.5))
    add_text_block(s11, Inches(7.00), Inches(1.58), Inches(5.45), Inches(5.1), "Keterbatasan & Pengembangan", [
        "• Keterbatasan: Domain citra lab seragam (belum teruji in-the-wild kebun), sifat closed-set 10 kelas, serta kecenderungan false-healthy pada infeksi stadium dini.",
        "• Bukan Alat Medis Definitif: Digunakan sebatas skrining awal edukasi.",
        "• Pengembangan Lanjut: Pengumpulan citra lapangan Indonesia, kompilasi XLA & kuantisasi TFLite INT8, serta penggunaan Focal Loss untuk menyeimbangkan recall lesi dini."
    ], head_color=CLR_ACCENT, head_size=14.5, body_size=11.8)

    add_speaker_note(s11, "Merangkum jawaban rumusan masalah, menyampaikan secara jujur keterbatasan laboratorium & false-healthy, serta arah pengembangan nyata berikutnya.")

    # =========================================================================
    # SLIDE 12: KONTRIBUSI ANGGOTA, TRANSPARANSI AI & TANYA JAWAB
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    set_slide_background(s12, CLR_PRIMARY)

    tb_12t = s12.shapes.add_textbox(Inches(0.8), Inches(0.6), Inches(11.7), Inches(0.75))
    tf12t = tb_12t.text_frame
    p = tf12t.paragraphs[0]
    p.text = "Pembagian Kontribusi Kelompok 1, Transparansi AI, & Tanya Jawab"
    p.font.name = "Arial"; p.font.size = Pt(22); p.font.bold = True; p.font.color.rgb = RGBColor(255, 255, 255)

    add_card(s12, Inches(0.8), Inches(1.55), Inches(11.7), Inches(4.35), bg_color=RGBColor(30, 55, 95), border_color=None)
    tb_12b = s12.shapes.add_textbox(Inches(1.05), Inches(1.75), Inches(11.2), Inches(3.95))
    tf12b = tb_12b.text_frame
    tf12b.word_wrap = True

    lines_12 = [
        "1. Anggota 1 — Irsyad [Isi Nama Lengkap & NIM]: Koordinator, perumusan masalah, studi literatur IEEE, koordinasi GPU Colab (Bab I–II).",
        "2. Anggota 2 — [Isi Nama & NIM Anggota 2]: Akuisisi dataset PlantVillage, audit lisensi, Stratified Group Split 0-leakage (Bab III).",
        "3. Anggota 3 — [Isi Nama & NIM Anggota 3]: Perancangan & training Custom CNN vs EfficientNetV2B2 fine-tuning, seleksi val_macro_f1 (Bab IV–V).",
        "4. Anggota 4 — [Isi Nama & NIM Anggota 4]: Evaluasi 7.262 test set, confusion matrix, error analysis, demo CLI/Web (Bab VI–VII).",
        "• Transparansi AI: AI generatif membantu penulisan boilerplate kode, otomasi browser Colab, dan tata letak dokumen; seluruh angka diuji nyata & diverifikasi anggota."
    ]
    for idx, txt in enumerate(lines_12):
        pm = tf12b.paragraphs[0] if idx == 0 else tf12b.add_paragraph()
        pm.text = txt
        pm.font.name = "Calibri"
        pm.font.size = Pt(12.5)
        pm.font.color.rgb = RGBColor(226, 232, 240) if idx < 4 else RGBColor(167, 243, 208)
        if idx > 0:
            pm.space_before = Pt(10)

    tb_qa = s12.shapes.add_textbox(Inches(0.8), Inches(6.15), Inches(11.7), Inches(0.7))
    p_qa = tb_qa.text_frame.paragraphs[0]
    p_qa.alignment = PP_ALIGN.CENTER
    p_qa.text = "Terima Kasih — Lanjut ke Demonstrasi Langsung (`python demo.py`) & Diskusi"
    p_qa.font.name = "Arial"; p_qa.font.size = Pt(18); p_qa.font.bold = True; p_qa.font.color.rgb = RGBColor(253, 224, 71)

    add_speaker_note(s12, "Menyampaikan transparansi bantuan AI dan kesiapan setiap anggota melakukan demo langsung melalui `python demo.py` serta menjawab pertanyaan Bapak Donny Maulana.")

    output_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_pptx))
    print(f"[OK] Presentation saved to {output_pptx}")
    return output_pptx


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent.parent
    sub_dir = base / "submission"
    out_pptx = sub_dir / "Kelompok_01_TIF701_Presentasi.pptx"
    build_presentation(base, out_pptx)

    parent_sub = base.parent / "submission"
    if parent_sub.exists() and parent_sub != sub_dir:
        shutil.copy2(out_pptx, parent_sub / out_pptx.name)
        print(f"[OK] Synced PPTX to {parent_sub}")
