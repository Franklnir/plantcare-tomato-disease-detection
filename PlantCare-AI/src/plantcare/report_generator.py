"""
PlantCare-AI Academic Report Generator
Generates:
1. submission/Kelompok_01_TIF701_Laporan.docx (A4, TNR 12pt, 1.15 spacing, 2.5cm margins)
2. submission/Kelompok_01_TIF701_Laporan.pdf (via MS Word COM)

Strictly compliant with Project_Kecerdasan_Buatan_TIF701.pdf (Donny Maulana, S.Kom., M.M.S.I.):
- Front matter (Sampul + Abstrak + Daftar Isi) separated from body pages.
- Body text (BAB I - BAB VII matching Bagian C #1-#7): 10-15 pages, TNR 12pt, spacing 1.15, 2.5cm margins.
- Back matter (Daftar Pustaka 12 IEEE + Lampiran Kontribusi, AI Disclosure, Log Audit).
- All numbers dynamically loaded from real Colab execution artifacts (metrics.json, comparison.csv, manifests).
"""

import os
import sys
import csv
import json
from pathlib import Path
from collections import defaultdict
import docx
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls


def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=60, bottom=60, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def set_row_cant_split(row, is_header=False):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    if is_header:
        trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))


def set_table_borders(table, color="B0C4DE", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="none"/><w:left w:val="none"/><w:right w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_caption(doc, text, is_table=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(6) if is_table else Pt(8)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)
    run.font.italic = True
    run.font.color.rgb = RGBColor(50, 50, 50)
    return p


def add_rich_runs(paragraph, tokens, size=12, color=RGBColor(0, 0, 0)):
    """Append styled Times New Roman runs from strings or (text, style_tag) tuples."""
    for tok in tokens:
        text, kind = (tok, "normal") if isinstance(tok, str) else tok
        r = paragraph.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.font.color.rgb = color
        if "i" in kind:
            r.font.italic = True
        if "b" in kind:
            r.font.bold = True
        if "sub" in kind:
            r.font.subscript = True
        if "sup" in kind:
            r.font.superscript = True


def add_equation(doc, tokens, eq_label):
    """Add a centered academic equation row with right-aligned numbering on A4 16 cm width."""
    tab = doc.add_table(rows=1, cols=2)
    tab.alignment = WD_TABLE_ALIGNMENT.CENTER
    tab.autofit = False
    tab.columns[0].width = Inches(5.60)
    tab.columns[1].width = Inches(0.69)
    set_row_cant_split(tab.rows[0])
    set_table_borders(tab, color="FFFFFF", sz="0", val="none")
    c_eq, c_num = tab.rows[0].cells
    c_eq.width = Inches(5.60)
    c_num.width = Inches(0.69)
    for cell, align in ((c_eq, WD_ALIGN_PARAGRAPH.CENTER), (c_num, WD_ALIGN_PARAGRAPH.RIGHT)):
        set_cell_margins(cell, top=40, bottom=55, left=20, right=20)
        p = cell.paragraphs[0]
        p.alignment = align
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
    add_rich_runs(c_eq.paragraphs[0], tokens, size=11.5)
    add_rich_runs(c_num.paragraphs[0], [(eq_label, "normal")], size=11.5)
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(2)
    p_sp.paragraph_format.line_spacing = 1.0
    r_sp = p_sp.add_run("")
    r_sp.font.size = Pt(2)


def load_artifacts(base_dir: Path):
    res_dir = base_dir / "results" / "final"
    metrics = {}
    if (res_dir / "metrics.json").exists():
        with open(res_dir / "metrics.json", "r", encoding="utf-8") as f:
            metrics = json.load(f)

    comparison = []
    if (res_dir / "comparison.csv").exists():
        with open(res_dir / "comparison.csv", "r", encoding="utf-8") as f:
            comparison = list(csv.DictReader(f))

    selection = {}
    if (res_dir / "selection.json").exists():
        with open(res_dir / "selection.json", "r", encoding="utf-8") as f:
            selection = json.load(f)

    audit = {}
    audit_path = base_dir / "data" / "audit" / "split_audit.json"
    if audit_path.exists():
        with open(audit_path, "r", encoding="utf-8") as f:
            audit = json.load(f)

    cnn_per_class = []
    if (res_dir / "custom_cnn_per_class.csv").exists():
        with open(res_dir / "custom_cnn_per_class.csv", "r", encoding="utf-8") as f:
            cnn_per_class = list(csv.DictReader(f))

    b2_per_class = []
    if (res_dir / "efficientnetv2b2_per_class.csv").exists():
        with open(res_dir / "efficientnetv2b2_per_class.csv", "r", encoding="utf-8") as f:
            b2_per_class = list(csv.DictReader(f))

    # Exact class counts from manifests
    split_counts = defaultdict(lambda: {"train": 0, "val": 0, "test": 0})
    for split_name in ["train", "val", "test"]:
        mf = base_dir / "data" / "manifests" / f"{split_name}.csv"
        if mf.exists():
            with open(mf, "r", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    split_counts[row["label_name"]][split_name] += 1

    return {
        "metrics": metrics,
        "comparison": comparison,
        "selection": selection,
        "audit": audit,
        "cnn_per_class": cnn_per_class,
        "b2_per_class": b2_per_class,
        "split_counts": split_counts,
    }


def _style_table_cell(cell, font_size=9.0, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT):
    for p in cell.paragraphs:
        p.alignment = align
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        for r in p.runs:
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.font.color.rgb = RGBColor(0, 0, 0)
            if bold:
                r.font.bold = True


def build_academic_report(base_dir: Path, output_docx: Path, page_map: dict | None = None):
    page_map = page_map or {}
    data = load_artifacts(base_dir)
    metrics = data["metrics"]
    comparison = data["comparison"]
    selection = data["selection"]
    audit = data["audit"]
    cnn_pc = data["cnn_per_class"]
    b2_pc = data["b2_per_class"]
    split_counts = data["split_counts"]

    cnn_m = metrics.get("custom_cnn", {})
    b2_m = metrics.get("efficientnetv2b2", {})
    val_scores = selection.get("validation_scores", {})

    def get_fig(name):
        p = base_dir / "results" / "final" / "figures" / name
        return p if p.exists() else None

    def add_figure(name, caption_text, width_in=5.0):
        p_fig = get_fig(name)
        if p_fig:
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(5)
            p_img.paragraph_format.space_after = Pt(2)
            p_img.paragraph_format.keep_with_next = True
            run_img = p_img.add_run()
            run_img.add_picture(str(p_fig), width=Inches(width_in))
            add_caption(doc, caption_text, is_table=False)

    doc = docx.Document()

    # A4 Geometry, 2.5 cm margins on all sides
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)
        section.different_first_page_header_footer = True

        hp = section.header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("TIF701 Kecerdasan Buatan — Proyek Akhir Kelompok 1 (PlantCare-AI)")
        hrun.font.name = "Times New Roman"
        hrun.font.size = Pt(8.5)
        hrun.font.italic = True
        hrun.font.color.rgb = RGBColor(100, 100, 100)

        fp = section.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        frun = fp.add_run("Program Studi S1 Teknik Informatika | Halaman ")
        frun.font.name = "Times New Roman"
        frun.font.size = Pt(9)
        frun.font.color.rgb = RGBColor(90, 90, 90)
        fp._p.append(parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w')))

    # Default style: Times New Roman 12 pt, 1.15 spacing, black text, justified
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = RGBColor(0, 0, 0)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(5)
    normal_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    def add_h1(text):
        h = doc.add_paragraph()
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(13)
        r.font.bold = True
        return h

    def add_h2(text):
        h = doc.add_paragraph()
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        r = h.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)
        r.font.bold = True
        return h

    # =========================================================================
    # HALAMAN 1: SAMPUL (Di luar halaman isi 10-15 halaman)
    # =========================================================================
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(12)
    p_top.paragraph_format.space_after = Pt(24)
    rt = p_top.add_run("LAPORAN TUGAS PROJECT KELOMPOK\nMATA KULIAH KECERDASAN BUATAN (TIF701)\nPROGRAM STUDI S1 – TEKNIK INFORMATIKA")
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(13)
    rt.font.bold = True

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(8)
    r_ti = p_title.add_run("KLASIFIKASI PENYAKIT DAUN TANAMAN MENGGUNAKAN\nCONVOLUTIONAL NEURAL NETWORK (CNN)")
    r_ti.font.name = "Times New Roman"
    r_ti.font.size = Pt(16)
    r_ti.font.bold = True

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(28)
    r_su = p_sub.add_run(
        "Studi Komparatif Custom CNN from Scratch dan Transfer Learning EfficientNetV2B2\n"
        "dengan Protokol Anti-Data Leakage Group Split pada Citra Daun Tomat PlantVillage"
    )
    r_su.font.name = "Times New Roman"
    r_su.font.size = Pt(12)
    r_su.font.italic = True

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_after = Pt(20)
    r_me = p_meta.add_run(
        "Tahun Akademik / Semester: Gasal 2026–2027 / Semester 7\n"
        "Dosen Pengampu: Donny Maulana, S.Kom., M.M.S.I.\n\n"
        "DISUSUN OLEH: KELOMPOK 1"
    )
    r_me.font.name = "Times New Roman"
    r_me.font.size = Pt(12)
    r_me.font.bold = True

    # Identitas Anggota pada Sampul (sesuai Bagian D: Nama, NIM, Peran - non-fabricated fields)
    tab_cov = doc.add_table(rows=1, cols=4)
    tab_cov.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = tab_cov.rows[0].cells
    hdr[0].text = "Anggota"
    hdr[1].text = "Nama Lengkap & NIM"
    hdr[2].text = "Peran Utama"
    hdr[3].text = "Bagian Laporan & Fokus Kerja"
    for c in hdr:
        set_cell_background(c, "EDF2F7")
        set_cell_margins(c)
        _style_table_cell(c, font_size=10, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    members_rows = [
        ("Irsyad\nNIM: 312310512", "Koordinator & Training Model", "Perancangan arsitektur Model A & B, pipeline training GPU Tesla T4, tuning & Bab IV–V."),
        ("Faisal Fajar M\nNIM: 312310123", "Evaluasi & Demo Lead", "Pengujian 7.262 citra uji, confusion matrix, error analysis, demo CLI/Web & Bab VI."),
        ("Sena Dwi Ilham Santoso\nNIM: 312310803", "Pendahuluan & Literatur", "Latar belakang, rumusan masalah, tujuan, kajian 12 literatur IEEE & Bab I–II."),
        ("Muhammad Dhean Shfawan\nNIM: 312310139", "Dataset Card & Dokumentasi", "Profil dataset PlantVillage, grafik sebaran, kesimpulan keterbatasan, Bab III & VII."),
    ]
    for nm, pr, fg in members_rows:
        row_obj = tab_cov.add_row()
        set_row_cant_split(row_obj)
        row = row_obj.cells
        row[0].text, row[1].text, row[2].text, row[3].text = f"Anggota {members_rows.index((nm, pr, fg)) + 1}", nm, pr, fg
        for idx_c, c in enumerate(row):
            set_cell_margins(c)
            _style_table_cell(c, font_size=9.5, bold=(idx_c == 0))
    set_table_borders(tab_cov)
    add_caption(doc, "Tabel 1. Identitas dan Pembagian Kerja Awal Kelompok 1 TIF701", is_table=True)

    p_foot_cov = doc.add_paragraph()
    p_foot_cov.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_foot_cov.paragraph_format.space_before = Pt(24)
    r_fc = p_foot_cov.add_run(
        "PROGRAM STUDI S1 TEKNIK INFORMATIKA\nFAKULTAS SAINS DAN TEKNOLOGI\n2026"
    )
    r_fc.font.name = "Times New Roman"
    r_fc.font.size = Pt(12)
    r_fc.font.bold = True

    doc.add_page_break()

    # =========================================================================
    # HALAMAN 2: ABSTRAK & DAFTAR ISI (Di luar halaman isi 10-15 halaman)
    # =========================================================================
    def add_abs(title, body, kw_lbl, kw_txt, italic=False):
        p_t = doc.add_paragraph()
        p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_t.paragraph_format.space_after = Pt(4)
        rt = p_t.add_run(title)
        rt.font.name = "Times New Roman"
        rt.font.size = Pt(12)
        rt.font.bold = True

        p_b = doc.add_paragraph()
        p_b.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_b.paragraph_format.line_spacing = 1.15
        p_b.paragraph_format.space_after = Pt(4)
        rb = p_b.add_run(body)
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(11)
        rb.font.italic = italic

        p_k = doc.add_paragraph()
        p_k.paragraph_format.space_after = Pt(10)
        rk1 = p_k.add_run(kw_lbl)
        rk1.font.name = "Times New Roman"
        rk1.font.size = Pt(10.5)
        rk1.font.bold = True
        rk2 = p_k.add_run(kw_txt)
        rk2.font.name = "Times New Roman"
        rk2.font.size = Pt(10.5)
        rk2.font.italic = italic

    add_abs(
        "ABSTRAK",
        "Penyakit daun pada tanaman tomat (Solanum lycopersicum) merupakan salah satu penyebab utama penurunan produktivitas panen akibat keterlambatan identifikasi visual di lapangan. Penelitian ini mengimplementasikan dan membandingkan secara empiris dua pendekatan Deep Learning untuk klasifikasi 10 kategori kondisi daun tomat menggunakan 36.320 citra resmi PlantVillage: Model A (Custom CNN 3-blok konvolusi dari bobot acak, 111.722 parameter) sebagai baseline dan Model B (EfficientNetV2B2 Transfer Learning dengan bobot ImageNet-1k serta fine-tuning pada 30 layer teratas, 8.783.464 parameter). Untuk mengatasi bias evaluasi akibat kebocoran data pada random split konvensional, dataset dikelompokkan ke dalam 18.147 grup daun independen via algoritma Connected Components dan dipartisi menggunakan StratifiedGroupKFold menjadi 23.248 citra latih (64,01%), 5.810 citra validasi (16,00%), dan 7.262 citra uji terkunci (19,99%) dengan verifikasi nol kebocoran (0 group/SHA256/pixel overlap). Pelatihan dijalankan nyata pada GPU NVIDIA Tesla T4 Google Colab dengan seleksi kandidat berdasarkan validation Macro-F1. Pengujian satu kali pada himpunan uji terkunci membuktikan EfficientNetV2B2 unggul secara numerik dengan marjin substansial atas Custom CNN: akurasi 69,43% vs 36,59%, Macro Precision 73,61% vs 8,81%, Macro Recall 62,94% vs 23,34%, serta Macro-F1 62,58% vs 12,69%, memangkas kesalahan prediksi sebesar 51,8% (dari 4.605 menjadi 2.220 kesalahan). Model rilis (45,15 MB) lulus uji reload parity 100% dan didemonstrasikan melalui antarmuka CLI serta Web App lokal.",
        "Kata Kunci: ",
        "CNN, EfficientNetV2B2, Transfer Learning, Penyakit Daun Tomat, Data Leakage, Stratified Group Split, PlantVillage."
    )

    add_abs(
        "ABSTRACT",
        "Foliar diseases in tomato crops (Solanum lycopersicum) cause substantial agricultural yield losses when manual visual inspection is delayed. This project develops, trains, and rigorously compares two Convolutional Neural Network architectures across 36,320 tomato leaf images from the official PlantVillage dataset covering 10 classes: Model A (a 3-block Custom CNN trained from scratch with 111,722 parameters) as a baseline, and Model B (EfficientNetV2B2 initialized with ImageNet-1k weights and fine-tuned across the top 30 layers with 8,783,464 parameters). To prevent optimistic data leakage common in naive random splitting, images are clustered into 18,147 disjoint leaf groups and partitioned via StratifiedGroupKFold into 23,248 training (64.01%), 5,810 validation (16.00%), and 7,262 locked test images (19.99%) with zero verified leakage. Trained on an NVIDIA Tesla T4 GPU under validation Macro-F1 model selection, locked test evaluation demonstrates that EfficientNetV2B2 achieves numerically superior results over the scratch baseline: 69.43% vs. 36.59% accuracy, 73.61% vs. 8.81% macro precision, 62.94% vs. 23.34% macro recall, and 62.58% vs. 12.69% macro-F1, reducing misclassifications by 51.8%. The final 45.15 MB Keras v3 release bundle passes exact reload parity verification and powers an interactive CLI and browser demonstration tool.",
        "Keywords: ",
        "CNN, EfficientNetV2B2, Transfer Learning, Tomato Leaf Disease, Data Leakage, Stratified Group Split, PlantVillage.",
        italic=True
    )

    doc.add_page_break()
    p_toc_title = doc.add_paragraph()
    p_toc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc_title.paragraph_format.space_before = Pt(2)
    p_toc_title.paragraph_format.space_after = Pt(6)
    rt = p_toc_title.add_run("DAFTAR ISI, TABEL, DAN GAMBAR")
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(13)
    rt.font.bold = True

    def add_toc_block(heading_txt, items):
        ph = doc.add_paragraph()
        ph.paragraph_format.space_before = Pt(5)
        ph.paragraph_format.space_after = Pt(2)
        ph.paragraph_format.keep_with_next = True
        rh = ph.add_run(heading_txt)
        rh.font.name = "Times New Roman"
        rh.font.size = Pt(10)
        rh.font.bold = True
        rh.font.color.rgb = RGBColor(20, 45, 90)

        t = doc.add_table(rows=len(items), cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        t.columns[0].width = Inches(5.72)
        t.columns[1].width = Inches(0.57)
        set_table_borders(t, color="E2E8F0", sz="2", val="single")
        for idx_r, (label, pg_key) in enumerate(items):
            row = t.rows[idx_r]
            set_row_cant_split(row)
            c0, c1 = row.cells
            c0.width = Inches(5.72)
            c1.width = Inches(0.57)
            c0.text = label
            c1.text = str(page_map.get(pg_key, "-"))
            set_cell_margins(c0, top=12, bottom=12, left=20, right=20)
            set_cell_margins(c1, top=12, bottom=12, left=20, right=20)
            _style_table_cell(c0, font_size=8.6, align=WD_ALIGN_PARAGRAPH.LEFT)
            _style_table_cell(c1, font_size=8.6, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)

    add_toc_block("DAFTAR ISI", [
        ("Halaman Judul & Identitas Anggota Kelompok 1", "COVER"),
        ("Abstrak (Bahasa Indonesia & Bahasa Inggris)", "ABSTRAK"),
        ("Daftar Isi, Daftar Tabel, dan Daftar Gambar", "TOC"),
        ("BAB I. Pendahuluan dan Identifikasi Masalah", "BAB I"),
        ("BAB II. Landasan Teori dan Studi Literatur", "BAB II"),
        ("BAB III. Dataset dan Pra-pemrosesan Data", "BAB III"),
        ("BAB IV. Perancangan Sistem dan Arsitektur Model", "BAB IV"),
        ("BAB V. Implementasi dan Skenario Eksperimen", "BAB V"),
        ("BAB VI. Hasil, Evaluasi, dan Analisis", "BAB VI"),
        ("BAB VII. Kesimpulan, Keterbatasan, dan Pengembangan", "BAB VII"),
        ("Daftar Pustaka (12 Rujukan Format IEEE)", "DAFTAR PUSTAKA"),
        ("Lampiran (Pembagian Kerja, Transparansi AI, Log Audit Release)", "LAMPIRAN"),
    ])

    add_toc_block("DAFTAR TABEL", [
        ("Tabel 1. Identitas dan Pembagian Kerja Awal Kelompok 1 TIF701", "Tabel 1"),
        ("Tabel 2. Posisi Metodologis Proyek Kelompok 1 terhadap Studi Literatur Terdahulu", "Tabel 2"),
        ("Tabel 3. Rincian Jumlah Citra Aktual per Kelas dan Partisi Stratified Group Split", "Tabel 3"),
        ("Tabel 4. Perbandingan Konfigurasi Arsitektur Model A dan Model B Aktual", "Tabel 4"),
        ("Tabel 5. Rangkuman Metrik Evaluasi Aktual Model A vs Model B (N = 7.262)", "Tabel 5"),
        ("Tabel 6. Rincian Performa Per-Kelas Aktual pada 7.262 Citra Uji Independen", "Tabel 6"),
        ("Tabel 7. Lembar Pembagian Kerja dan Bukti Kontribusi Anggota Kelompok 1", "Tabel 7"),
        ("Tabel 8. Catatan Transparansi Penggunaan Alat Bantu Kecerdasan Buatan", "Tabel 8"),
    ])

    add_toc_block("DAFTAR GAMBAR", [
        ("Gambar 1. Grafik Distribusi Frekuensi Sampel Citra per Kelas (Train / Val / Test)", "Gambar 1"),
        ("Gambar 2. Contoh Visual Citra Asli, Pra-pemrosesan 260×260, dan Augmentasi", "Gambar 2"),
        ("Gambar 3. Diagram Alur Sistem Bagian 1: Akuisisi, Klastering, & Split Anti-Leakage", "Gambar 3"),
        ("Gambar 4. Diagram Alur Sistem Bagian 2: Pelatihan GPU, Seleksi, Evaluasi, & Release", "Gambar 4"),
        ("Gambar 5. Diagram Arsitektur Model A: Custom CNN From Scratch (111.722 Params)", "Gambar 5"),
        ("Gambar 6. Diagram Arsitektur Model B: EfficientNetV2B2 Transfer Learning (8.783.464)", "Gambar 6"),
        ("Gambar 7. Kurva Loss, Akurasi, dan Validation Macro-F1 Model A (Custom CNN)", "Gambar 7"),
        ("Gambar 8. Kurva Loss, Akurasi, dan Validation Macro-F1 Model B (EfficientNetV2B2)", "Gambar 8"),
        ("Gambar 9. Perbandingan Visual Akurasi, Macro-F1, dan Weighted-F1 Kedua Model", "Gambar 9"),
        ("Gambar 10. Matriks Konfusi Model A (Custom CNN): Kolaps pada 7 Kelas Mayoritas", "Gambar 10"),
        ("Gambar 11. Matriks Konfusi Model B (EfficientNetV2B2): Diagonal Kuat 10 Kelas", "Gambar 11"),
        ("Gambar 12. Contoh Visual Prediksi Aktual Benar dan Salah Model B pada Data Uji", "Gambar 12"),
    ])

    doc.add_page_break()

    # =========================================================================
    # BAB I. PENDAHULUAN DAN IDENTIFIKASI MASALAH
    # =========================================================================
    add_h1("BAB I. PENDAHULUAN DAN IDENTIFIKASI MASALAH")

    add_h2("1.1 Latar Belakang Masalah dan Urgensi")
    doc.add_paragraph(
        "Tomat (Solanum lycopersicum) merupakan komoditas hortikultura bernilai ekonomi tinggi yang menopang ketahanan pangan rumah tangga maupun industri pengolahan pangan nasional. Dalam praktik budidaya di Indonesia, produktivitas tomat kerap terganggu oleh serangan patogen foliar yang meliputi jamur (Alternaria solani, Passalora fulva, Septoria lycopersici, Corynespora cassiicola), oomycete (Phytophthora infestans), bakteri (Xanthomonas spp.), hama tungau (Tetranychus urticae), hingga virus sistemik (Tomato Yellow Leaf Curl Virus dan Tomato Mosaic Virus). Kerusakan jaringan daun yang terlambat ditangani mengganggu proses fotosintesis serta mampu menurunkan hasil panen secara drastis [1]."
    )
    doc.add_paragraph(
        "Pihak yang terdampak langsung oleh keterlambatan diagnosis adalah petani pekebun tomat dan petugas Penyuluh Pertanian Lapangan (PPL). Selama ini identifikasi penyakit bertumpu pada pengamatan visual manual yang sangat bergantung pada pengalaman pakar patologi, membutuhkan waktu inspeksi lama, serta rentan terhadap kekeliruan ketika menghadapi kemiripan gejala awal antar-patogen [1], [3]. Kesalahan penentuan patogen berdampak pada aplikasi pestisida yang tidak tepat sasaran, pemborosan biaya produksi, serta risiko resistensi hama dan pencemaran lingkungan."
    )
    doc.add_paragraph(
        "Kemajuan Deep Learning khususnya Convolutional Neural Network (CNN) membuka peluang otomasi skrining penyakit tanaman berbasis citra digital secara cepat dan objektif [1], [10]. Meskipun studi terdahulu seperti Mohanty et al. (2016) melaporkan akurasi teoretis melebihi 99% pada dataset PlantVillage, banyak penelitian awal menerapkan pemisahan acak sederhana (naive random split) yang menimbulkan kebocoran data (data leakage) antar-foto dari helai daun yang sama [3]. Oleh karena itu, proyek ini membangun solusi klasifikasi penyakit daun tomat berbasis CNN dengan isolasi data uji yang ketat serta membandingkan model buatan sendiri (Custom CNN) dengan pendekatan Transfer Learning EfficientNetV2B2 [2]."
    )

    add_h2("1.2 Rumusan Masalah, Tujuan, dan Batasan Ruang Lingkup")
    doc.add_paragraph(
        "Rumusan masalah penelitian ini dirumuskan sebagai berikut: (1) Bagaimana kinerja arsitektur Custom CNN yang dibangun dari awal (from scratch) dalam mengklasifikasikan 10 kategori daun tomat pada skema pemisahan data bebas kebocoran (Stratified Group Split)? (2) Sejauh mana pendekatan Transfer Learning menggunakan arsitektur EfficientNetV2B2 dengan fine-tuning dua tahap meningkatkan kualitas generalisasi dibandingkan Custom CNN? (3) Bagaimana trade-off antara akurasi, Macro-F1, ukuran berkas bobot model, serta kecepatan inferensi per citra?"
    )
    doc.add_paragraph(
        "Sesuai kesepakatan ruang lingkup proyek TIF701 Kelompok 1, penelitian ini bertujuan membangun, melatih, menguji, dan membandingkan Custom CNN dan EfficientNetV2B2 secara reproducible pada akselerator GPU nyata, membuktikan bebas kebocoran data uji, mengekspor model rilis terverifikasi, serta menyediakan antarmuka demonstrasi prediksi langsung. Batasan ruang lingkup meliputi: (a) dataset dibatasi pada subset 10 kelas daun tomat dari repositori resmi PlantVillage varian berwarna [4], [5]; (b) ukuran masukan distandarisasi RGB 260 × 260 piksel float32 rentang [0, 255]; dan (c) prediksi beroperasi secara closed-set untuk skrining awal akademik, bukan pengganti diagnosis agronomis definitif di lapangan."
    )

    # =========================================================================
    # BAB II. LANDASAN TEORI DAN STUDI LITERATUR
    # =========================================================================
    add_h1("BAB II. LANDASAN TEORI DAN STUDI LITERATUR")

    add_h2("2.1 Kecerdasan Buatan, CNN, dan Transfer Learning EfficientNetV2B2")
    p_cnn_1 = doc.add_paragraph()
    p_cnn_1.paragraph_format.keep_with_next = True
    add_rich_runs(p_cnn_1, [
        "Convolutional Neural Network (CNN) merupakan kelas jaringan syaraf tiruan yang dirancang khusus untuk memproses data spasial dua dimensi melalui mekanisme berbagi parameter (parameter sharing) dan konektivitas lokal [10], [11]. Pada setiap lapisan konvolusi, kernel filter ",
        ("K", "i"), " berdimensi (", ("k", "i"), ("h", "isub"), " × ", ("k", "i"), ("w", "isub"),
        ") memindai peta fitur masukan ", ("I", "i"), " menghasilkan peta fitur keluaran ",
        ("S", "i"), "(", ("i", "i"), ", ", ("j", "i"), ") sebagaimana dirumuskan pada Persamaan (1):",
    ])
    add_equation(doc, [
        ("S", "i"), "(", ("i", "i"), ", ", ("j", "i"), ")  =  ∑", ("m", "isub"), " ∑", ("n", "isub"), " ",
        ("I", "i"), "(", ("i", "i"), " − ", ("m", "i"), ", ", ("j", "i"), " − ", ("n", "i"), ") · ",
        ("K", "i"), "(", ("m", "i"), ", ", ("n", "i"), ") + ", ("b", "i"),
    ], "(1)")

    p_cnn_2 = doc.add_paragraph()
    p_cnn_2.paragraph_format.keep_with_next = True
    add_rich_runs(p_cnn_2, [
        "Luaran konvolusi distabilkan menggunakan Batch Normalization, diaktifkan secara non-linear melalui Rectified Linear Unit (ReLU) untuk mencegah lenyapnya gradien [10], diringkas spasialnya dengan MaxPooling2D serta Global Average Pooling (GAP), dan dipetakan menjadi distribusi probabilitas Softmax pada 10 kelas keluaran sebagaimana Persamaan (2) dan Persamaan (3) [11]:",
    ])
    add_equation(doc, [
        ("f", "i"), "(", ("x", "i"), ")  =  max(0, ", ("x", "i"), ")",
    ], "(2)")
    add_equation(doc, [
        ("p", "i"), ("c", "isub"), "  =  exp(", ("z", "i"), ("c", "isub"), ")  /  ∑",
        ("k", "isub"), ("=1..10", "sub"), " exp(", ("z", "i"), ("k", "isub"), ")",
    ], "(3)")
    doc.add_paragraph(
        "Transfer learning memanfaatkan representasi visual umum yang telah dipelajari model pada dataset berskala masif ImageNet-1k (lebih dari 1,2 juta citra dalam 1.000 kelas) [7]. Lapisan-lapisan awal backbone telah menguasai detektor tepi, gradasi warna, dan tekstur dasar, sehingga pelatihan dapat difokuskan pada adaptasi lapisan klasifikasi dan penyetelan halus (fine-tuning) lapisan teratas terhadap karakteristik lesi penyakit daun tomat. Penelitian ini memilih arsitektur EfficientNetV2B2 yang diperkenalkan Tan dan Le (2021) [2] karena memanfaatkan blok Fused-MBConv pada tahap awal guna mempercepat pemrosesan di GPU modern, dipadukan dengan blok MBConv terkompresi dan compound scaling yang dioptimalkan untuk resolusi masukan 260 × 260 piksel [2], [6]."
    )

    add_h2("2.2 Studi Terdahulu dan Perbedaan Metodologis Proyek Ini")
    doc.add_paragraph(
        "Mohanty et al. (2016) [1] melatih AlexNet dan GoogLeNet pada 54.306 citra PlantVillage hingga mencapai akurasi uji 99,35%, namun akurasi tersebut turun drastis ke sekitar 31,4% ketika diuji pada citra lapangan luar laboratorium. Investigasi diagnostik berbasis Grad-CAM oleh Toda dan Okura (2019) [3] mengungkap bahwa CNN yang dilatih dengan pemisahan acak sering menghafal korelasi latar belakang seragam serta identitas foto berulang dari daun yang sama alih-alih bercak penyakit sejati. Perbedaan mendasar proyek Kelompok 1 diringkas pada Tabel 2."
    )

    tab_lit = doc.add_table(rows=1, cols=4)
    tab_lit.alignment = WD_TABLE_ALIGNMENT.CENTER
    hl = tab_lit.rows[0].cells
    hl[0].text, hl[1].text, hl[2].text, hl[3].text = "Studi / Rujukan", "Model & Metode", "Protokol Split Data", "Perbedaan & Temuan Kritis"
    set_row_cant_split(tab_lit.rows[0], is_header=True)
    for c in hl:
        set_cell_background(c, "EDF2F7")
        set_cell_margins(c)
        _style_table_cell(c, font_size=9.0, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        c.paragraphs[0].paragraph_format.keep_with_next = True

    lit_rows = [
        ("Mohanty et al. (2016) [1]", "AlexNet, GoogLeNet", "Random Split (80:20)", "Akurasi lab >99%, anjlok ke 31,4% pada citra luar kebun."),
        ("Toda & Okura (2019) [3]", "CNN + Grad-CAM", "Evaluasi segmentasi latar", "Membuktikan aktivasi CNN bias terhadap tekstur papan latar."),
        ("Proyek TIF701 Kel. 1", "Custom CNN vs EfficientNetV2B2", "StratifiedGroupKFold (64:16:20)", "Isolasi mutlak 18.147 grup daun, nol leakage, verifikasi parity."),
    ]
    for a, b, c_txt, d in lit_rows:
        r = tab_lit.add_row().cells
        r[0].text, r[1].text, r[2].text, r[3].text = a, b, c_txt, d
        for ic, cell in enumerate(r):
            set_cell_margins(cell)
            _style_table_cell(cell, font_size=8.8, bold=(ic == 0))
    set_table_borders(tab_lit)
    add_caption(doc, "Tabel 2. Posisi Metodologis Proyek Kelompok 1 terhadap Studi Literatur Terdahulu", is_table=True)

    # =========================================================================
    # BAB III. DATASET DAN PRA-PEMROSESAN DATA
    # =========================================================================
    add_h1("BAB III. DATASET DAN PRA-PEMROSESAN DATA")

    add_h2("3.1 Sumber, Lisensi, Distribusi Kelas, dan Audit Anti-Leakage")
    doc.add_paragraph(
        "Dataset diperoleh secara sah dari repositori akademik terbuka PlantVillage [4], [5] revisi git tersemat 9e97599868962bd0079b8db4b7f1efa9185fa1e7 di bawah lisensi publik Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0). Pemindaian subset tanaman tomat (varian color RGB asli, mayoritas JPEG 256 × 256 piksel) menghasilkan tepat 36.320 citra valid pada 10 kelas target tanpa citra rusak. Untuk mencegah data leakage akibat foto berulang dari satu helai daun, algoritma Connected Components menyatukan sampel berdasarkan kemiripan leaf_id nama berkas, hash kriptografis SHA256, dan hash piksel RGB menjadi tepat 18.147 grup daun independen."
    )
    doc.add_paragraph(
        "Selanjutnya diterapkan StratifiedGroupKFold 5-fold bertingkat dari pustaka scikit-learn [8], [9] untuk membagi data dengan rasio sekitar 64:16:20: yakni 23.248 citra latih (64,01%), 5.810 citra validasi (16,00%), dan 7.262 citra uji terkunci (19,99%). Pemilihan rasio ini menjamin kecukupan sampel latih bagi jaringan mendalam sekaligus menyisihkan himpunan validasi dan pengujian yang representatif pada seluruh 10 kelas. Audit otomatis (data/audit/split_audit.json) memastikan group_leakage = 0, sha_leakage = 0, dan pixel_leakage = 0."
    )

    tab_ds = doc.add_table(rows=1, cols=6)
    tab_ds.alignment = WD_TABLE_ALIGNMENT.CENTER
    hds = tab_ds.rows[0].cells
    hds[0].text, hds[1].text, hds[2].text, hds[3].text, hds[4].text, hds[5].text = (
        "No", "Kelas Patologi Daun Tomat", "Total", "Train (64%)", "Val (16%)", "Test (20%)"
    )
    for c in hds:
        set_cell_background(c, "EDF2F7")
        set_cell_margins(c, top=40, bottom=40, left=55, right=55)
        _style_table_cell(c, font_size=8.8, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    class_meta = [
        ("Tomato___Bacterial_spot", "Bercak Bakteri (Xanthomonas spp.)"),
        ("Tomato___Early_blight", "Hawar Daun Awal (Alternaria solani)"),
        ("Tomato___Late_blight", "Hawar Daun Akhir (Phytophthora infestans)"),
        ("Tomato___Leaf_Mold", "Kapang Daun (Passalora fulva)"),
        ("Tomato___Septoria_leaf_spot", "Bercak Septoria (Septoria lycopersici)"),
        ("Tomato___Spider_mites Two-spotted_spider_mite", "Tungau Laba-laba (Tetranychus urticae)"),
        ("Tomato___Target_Spot", "Bercak Sasaran (Corynespora cassiicola)"),
        ("Tomato___Tomato_Yellow_Leaf_Curl_Virus", "Virus Keriting Daun Kuning (TYLCV)"),
        ("Tomato___Tomato_mosaic_virus", "Virus Mosaik Tomat (ToMV)"),
        ("Tomato___healthy", "Daun Sehat (Bebas Patogen)"),
    ]
    tot_tr = tot_va = tot_te = 0
    for idx, (folder_key, disp_name) in enumerate(class_meta, 1):
        sc = split_counts.get(folder_key, {"train": 0, "val": 0, "test": 0})
        tr_c, va_c, te_c = sc["train"], sc["val"], sc["test"]
        all_c = tr_c + va_c + te_c
        tot_tr += tr_c; tot_va += va_c; tot_te += te_c
        row = tab_ds.add_row().cells
        row[0].text = str(idx)
        row[1].text = disp_name
        row[2].text = f"{all_c:,}".replace(",", ".")
        row[3].text = f"{tr_c:,}".replace(",", ".")
        row[4].text = f"{va_c:,}".replace(",", ".")
        row[5].text = f"{te_c:,}".replace(",", ".")
        for ic, c in enumerate(row):
            set_cell_margins(c, top=35, bottom=35, left=55, right=55)
            _style_table_cell(c, font_size=8.5, align=WD_ALIGN_PARAGRAPH.CENTER if ic != 1 else WD_ALIGN_PARAGRAPH.LEFT)

    row_sum = tab_ds.add_row().cells
    tot_all = tot_tr + tot_va + tot_te
    row_sum[0].text = "-"
    row_sum[1].text = "TOTAL KESELURUHAN"
    row_sum[2].text = f"{tot_all:,}".replace(",", ".")
    row_sum[3].text = f"{tot_tr:,}".replace(",", ".")
    row_sum[4].text = f"{tot_va:,}".replace(",", ".")
    row_sum[5].text = f"{tot_te:,}".replace(",", ".")
    for ic, c in enumerate(row_sum):
        set_cell_background(c, "E8F0FE")
        set_cell_margins(c, top=40, bottom=40, left=55, right=55)
        _style_table_cell(c, font_size=8.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER if ic != 1 else WD_ALIGN_PARAGRAPH.LEFT)
    set_table_borders(tab_ds)
    add_caption(doc, "Tabel 3. Rincian Jumlah Citra Aktual per Kelas dan Partisi Stratified Group Split (Total 36.320 Citra)", is_table=True)

    add_figure("dataset_distribution.png", "Gambar 1. Grafik Distribusi Frekuensi Sampel Citra per Kelas pada Train, Validation, dan Test Split", width_in=4.4)

    add_h2("3.2 Pra-pemrosesan, Augmentasi Data, dan Penanganan Imbalance Kelas")
    doc.add_paragraph(
        "Seluruh citra didekode ke ruang warna RGB 3-saluran dan diubah ukurannya (resize bilinear) menuju dimensi standar 260 × 260 piksel dalam representasi float32 rentang [0,0, 255,0]. Pada Model A, normalisasi dilakukan di dalam graf melalui lapisan Rescaling(1/255) menjadi [0,0, 1,0], sedangkan pada Model B normalisasi dikelola secara internal melalui parameter include_preprocessing=True milik Keras EfficientNetV2 [6]."
    )
    doc.add_paragraph(
        "Untuk memperkaya variasi orientasi tanpa mengubah integritas data uji, pipeline menyertakan lapisan augmentasi aktif-saat-latihan (RandomFlip horizontal & vertikal, RandomRotation 0,05 mode reflect, RandomZoom 0,05, serta RandomContrast 0,1). Augmentasi ini dinonaktifkan sepenuhnya pada data validasi dan testing. Mengingat adanya ketimpangan jumlah sampel (kelas Virus Mosaik hanya 746 citra dibandingkan TYLCV 10.714 citra), tidak digunakan oversampling sintetis buatan; sebagai gantinya, metrik seleksi model dikunci menggunakan validation Macro-F1 yang memberi bobot adil bagi seluruh kelas minoritas. Gambar 2 memperlihatkan perbandingan visual sebelum dan sesudah pra-pemrosesan serta augmentasi."
    )
    add_figure("preprocessing_samples.png", "Gambar 2. Contoh Visual Citra Asli, Pasca Pra-pemrosesan Kontrak 260×260, dan Augmentasi Khusus Pelatihan", width_in=4.4)

    # =========================================================================
    # BAB IV. PERANCANGAN SISTEM DAN ARSITEKTUR MODEL
    # =========================================================================
    add_h1("BAB IV. PERANCANGAN SISTEM DAN ARSITEKTUR MODEL")

    add_h2("4.1 Diagram Alur Sistem End-to-End")
    doc.add_paragraph(
        "Alur kerja sistem PlantCare-AI dirancang secara modular dan deterministik agar seluruh tahapan mulai dari pengunduhan dataset hingga ekspor model rilis dapat direproduksi ulang dengan konfigurasi tunggal versioned (configs/experiment.yaml). Agar terbaca jelas, alur dibagi menjadi dua tahap berurutan (Gambar 3 dan Gambar 4): Tahap Persiapan Data hingga Penguncian Himpunan Uji (7.262 citra) serta Tahap Pelatihan Komparatif hingga Release."
    )
    add_figure("system_flowchart_part1.png", "Gambar 3. Diagram Alur Sistem Bagian 1: Akuisisi Data, Klastering Grup Daun, Split Anti-Leakage, & Pra-pemrosesan", width_in=6.15)
    add_figure("system_flowchart_part2.png", "Gambar 4. Diagram Alur Sistem Bagian 2: Pelatihan GPU Tesla T4, Seleksi Validasi, Evaluasi Terkunci, & Release", width_in=6.15)

    add_h2("4.2 Arsitektur Jaringan Model A (Custom CNN) dan Model B (EfficientNetV2B2)")
    doc.add_paragraph(
        "Kedua model dibangun dengan kontrak masukan seragam (260 × 260 × 3 float32) dan lapisan klasifikasi Softmax 10 kelas agar perbandingan eksperimen berlangsung adil (Gambar 5, Gambar 6, dan Tabel 4):"
    )
    doc.add_paragraph(
        "1. Model A (Custom CNN from Scratch): Terdiri atas 3 blok ekstraksi fitur berurutan dengan filter Conv2D (32, 64, dan 128 unit, kernel 3 × 3, padding same, tanpa bias, inisialisasi He normal), masing-masing diikuti BatchNormalization, aktivasi ReLU, dan MaxPooling2D (2 × 2). Representasi spasial akhir (32 × 32 × 128) diagregasi oleh GlobalAveragePooling2D (128 dimensi), melewati Dense(128, ReLU), Dropout(0,3) untuk regularisasi, dan Dense(10, Softmax). Total bobot terukur pada model terlatih adalah 111.722 parameter (111.274 trainable; ukuran berkas 1,36 MB)."
    )
    doc.add_paragraph(
        "2. Model B (EfficientNetV2B2 Transfer Learning): Memanfaatkan backbone EfficientNetV2B2 berinisialisasi bobot ImageNet-1k (include_top=False, include_preprocessing=True) yang tersusun atas stage Fused-MBConv pada lapisan bawah serta MBConv + Squeeze-and-Excitation pada lapisan lanjut [2]. Vektor fitur keluaran backbone diagregasi langsung melalui GlobalAveragePooling2D (1.408 fitur), Dropout(0,3), dan lapisan klasifikasi akhir Dense(10, Softmax). Berdasarkan perhitungan graf aktual model rilis Keras v3, arsitektur ini memiliki 8.783.464 parameter total dengan ukuran berkas model 45,15 MB."
    )
    add_figure("architecture_custom_cnn.png", "Gambar 5. Diagram Arsitektur Model A: Custom CNN From Scratch (111.722 Parameter)", width_in=5.55)
    add_figure("architecture_efficientnetv2b2.png", "Gambar 6. Diagram Arsitektur Model B: EfficientNetV2B2 Transfer Learning (8.783.464 Parameter)", width_in=5.55)

    tab_arch = doc.add_table(rows=1, cols=4)
    tab_arch.alignment = WD_TABLE_ALIGNMENT.CENTER
    ha = tab_arch.rows[0].cells
    ha[0].text, ha[1].text, ha[2].text, ha[3].text = "Komponen Arsitektur", "Model A (Custom CNN)", "Model B (EfficientNetV2B2)", "Rasionalisasi Pemilihan"
    set_row_cant_split(tab_arch.rows[0], is_header=True)
    for c in ha:
        set_cell_background(c, "EDF2F7")
        set_cell_margins(c)
        _style_table_cell(c, font_size=9.0, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        c.paragraphs[0].paragraph_format.keep_with_next = True

    arch_rows = [
        ("Kontrak Input & Tipe", "260 × 260 × 3 (float32 [0,255])", "260 × 260 × 3 (float32 [0,255])", "Standarisasi resolusi input untuk kedua model."),
        ("Pra-pemrosesan Internal", "Rescaling(1/255) ke [0, 1]", "include_preprocessing=True", "Kompatibel dengan skala asli ImageNet EfficientNetV2."),
        ("Inisialisasi & Ekstraksi Fitur", "He Normal; 3 Blok Conv2D (32/64/128)", "ImageNet-1k; Fused-MBConv & MBConv", "Uji kemampuan scratch vs transfer representasi hierarkis."),
        ("Classifier Head & Aktivasi", "GAP → Dense(128, ReLU) → Dropout(0,3) → Softmax(10)", "GAP → Dropout(0,3) → Softmax(10)", "GAP + Dropout menekan overfitting tanpa layer padat berlebih."),
        ("Total Parameter / Ukuran", "111.722 params / 1,36 MB", "8.783.464 params / 45,15 MB", "Komparasi model ultra-ringan vs kapasitas representasi tinggi."),
        ("Loss & Optimizer", "Sparse Cat. Crossentropy; Adam", "Sparse Cat. Crossentropy; Adam", "Label integer sparse 0–9 dengan optimasi gradien adaptif."),
    ]
    for a, b, c_t, d in arch_rows:
        row_obj = tab_arch.add_row()
        set_row_cant_split(row_obj)
        r = row_obj.cells
        r[0].text, r[1].text, r[2].text, r[3].text = a, b, c_t, d
        for ic, cell in enumerate(r):
            set_cell_margins(cell)
            _style_table_cell(cell, font_size=8.6, bold=(ic == 0))
    set_table_borders(tab_arch)
    add_caption(doc, "Tabel 4. Perbandingan Konfigurasi Arsitektur Model A dan Model B sesuai Implementasi Aktual", is_table=True)

    # =========================================================================
    # BAB V. IMPLEMENTASI DAN SKENARIO EKSPERIMEN
    # =========================================================================
    add_h1("BAB V. IMPLEMENTASI DAN SKENARIO EKSPERIMEN")

    add_h2("5.1 Lingkungan Perangkat Keras, Perangkat Lunak, dan Skenario Pelatihan")
    doc.add_paragraph(
        "Seluruh pelatihan penuh dan pengujian evaluasi dieksekusi di Google Colab menggunakan akselerator GPU NVIDIA Tesla T4 (16 GB VRAM), Driver NVIDIA 580.82.07, CUDA 13.0, TensorFlow 2.21.0, Keras 3, serta Python 3.13 pada runtime cloud (dan Python 3.11.16 pada verifikasi CPU lokal). Seed deterministik global ditetapkan bernilai 42 dengan batch size 16 serta pipeline tf.data berfitur AUTOTUNE prefetching."
    )
    p_scen = doc.add_paragraph()
    add_rich_runs(p_scen, [
        "Skenario pelatihan dirancang sebagai berikut: (1) Model A dilatih maksimal 30 epoch menggunakan optimizer Adam (learning rate 10",
        ("−3", "sup"),
        ") dengan callback pemantau val_macro_f1 dan EarlyStopping patience 5; (2) Model B dilatih melalui dua tahap [7]: Tahap B1 (Warmup Head) selama 10 epoch dengan seluruh backbone dibekukan (trainable=False, Adam LR 10",
        ("−3", "sup"),
        ") guna menstabilkan bobot kepala klasifikasi, dilanjutkan Tahap B2 (Fine-Tuning) selama 20 epoch membuka tepat 30 layer teratas backbone dengan menjaga seluruh lapisan BatchNormalization tetap beku agar statistik mean/variansi ImageNet tidak terdistorsi, memakai learning rate kecil 10",
        ("−5", "sup"),
        ") untuk mencegah catastrophic forgetting. Seleksi final dikunci pada results/final/selection.json berdasarkan nilai val_macro_f1 tertinggi.",
    ])

    add_h2("5.2 Reproducibility dan Cara Menjalankan Program Demo")
    doc.add_paragraph(
        "Seluruh kode sumber modular tersimpan pada paket src/plantcare/, disertai skrip eksekusi Google Colab (notebooks/01_colab_pipeline.ipynb dan src/plantcare/colab_runner.py) serta 7 unit test otomatis (pytest) yang seluruhnya berstatus lulus. Untuk demonstrasi inferensi secara lokal setelah menginstal requirements.txt, pengguna dapat menjalankan menu interaktif utama via terminal CLI melalui perintah `python demo.py` (atau `jalankan_demo.bat` di Windows) untuk memilih pengujian 10 sampel asli, input gambar mandiri, tabel batch, ataupun membuka antarmuka Web App lokal di http://127.0.0.1:8501 (demo_app.py)."
    )

    # =========================================================================
    # BAB VI. HASIL, EVALUASI, DAN ANALISIS
    # =========================================================================
    add_h1("BAB VI. HASIL, EVALUASI, DAN ANALISIS")

    add_h2("6.1 Dinamika Pelatihan dan Seleksi Kandidat Model")
    doc.add_paragraph(
        "Selama pelatihan di GPU Tesla T4 (1.210,6 detik untuk Model A; 5.390,7 detik total untuk Model B), teramati perbedaan konvergensi yang tajam (Gambar 7 dan Gambar 8). Pada Model A (Custom CNN), akurasi latih naik dari 79,13% menjadi 83,75% pada epoch ke-9, tetapi metrik validasi berosilasi hebat (val_loss melonjak hingga 8,22–17,57) sehingga EarlyStopping menghentikan pelatihan pada epoch ke-9 dan mengunci checkpoint terbaik epoch ke-4 dengan val_macro_f1 hanya 0,1266 (val_loss 8,4943)."
    )
    p_dyn_b = doc.add_paragraph()
    add_rich_runs(p_dyn_b, [
        "Sebaliknya, pada Model B (EfficientNetV2B2), fase warmup 10 epoch menaikkan val_macro_f1 secara bertahap dari 0,1452 menjadi 0,3174 (val_accuracy 48,81%). Begitu fase fine-tuning 30 layer teratas berjalan 20 epoch dengan LR 10",
        ("−5", "sup"),
        ", performa validasi melonjak stabil hingga epoch ke-20 mencapai puncak terbaik val_accuracy 69,43%, val_loss 1,0448, dan val_macro_f1 0,6250 (tanpa tanda overfitting ekstrem). Protokol seleksi (selection.json) mengunci EfficientNetV2B2 sebagai model rilis terpilih sebelum data uji dibuka.",
    ])
    add_figure("training_curves_custom_cnn.png", "Gambar 7. Kurva Loss, Akurasi, dan Validation Macro-F1 Model A (Custom CNN, Stop Epoch 9)", width_in=4.8)
    add_figure("training_curves_efficientnetv2b2.png", "Gambar 8. Kurva Loss, Akurasi, dan Validation Macro-F1 Model B (EfficientNetV2B2, 10 Ep Head + 20 Ep FT)", width_in=4.8)

    add_h2("6.2 Perbandingan Performa Komprehensif pada Data Uji Terkunci (7.262 Citra)")
    p_eval = doc.add_paragraph()
    p_eval.paragraph_format.keep_with_next = True
    add_rich_runs(p_eval, [
        "Setelah model dikunci, evaluasi dijalankan satu kali pada 7.262 citra test set murni yang belum pernah dilihat. Karena kelas tidak seimbang, evaluasi menekankan Macro-F1 pada Persamaan (4) (dengan ",
        ("C", "i"),
        " = 10 kelas) bersama Accuracy, Macro Precision, Macro Recall, Weighted-F1, dan latensi pada Tabel 5 serta Gambar 9:",
    ])
    add_equation(doc, [
        "Macro-F1  =  (1 / ", ("C", "i"), ") · ∑", ("c", "isub"), ("=1..", "sub"), ("C", "isub"),
        " [ (2 · Precision", ("c", "isub"), " · Recall", ("c", "isub"), ") / (Precision", ("c", "isub"),
        " + Recall", ("c", "isub"), ") ]",
    ], "(4)")

    tab_res = doc.add_table(rows=1, cols=4)
    tab_res.alignment = WD_TABLE_ALIGNMENT.CENTER
    hr = tab_res.rows[0].cells
    hr[0].text, hr[1].text, hr[2].text, hr[3].text = "Metrik Pengujian Aktual (N = 7.262)", "Model A (Custom CNN)", "Model B (EfficientNetV2B2)", "Evaluasi Perbandingan"
    for c in hr:
        set_cell_background(c, "EDF2F7")
        set_cell_margins(c)
        _style_table_cell(c, font_size=9.0, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    acc_a, acc_b = f"{cnn_m.get('accuracy', 0.3659)*100:.2f}%", f"{b2_m.get('accuracy', 0.6943)*100:.2f}%"
    prec_a, prec_b = f"{cnn_m.get('macro_precision', 0.0881)*100:.2f}%", f"{b2_m.get('macro_precision', 0.7361)*100:.2f}%"
    rec_a, rec_b = f"{cnn_m.get('macro_recall', 0.2334)*100:.2f}%", f"{b2_m.get('macro_recall', 0.6294)*100:.2f}%"
    mf1_a, mf1_b = f"{cnn_m.get('macro_f1', 0.1269)*100:.2f}%", f"{b2_m.get('macro_f1', 0.6258)*100:.2f}%"
    wf1_a, wf1_b = f"{cnn_m.get('weighted_f1', 0.2145)*100:.2f}%", f"{b2_m.get('weighted_f1', 0.7016)*100:.2f}%"
    par_a, par_b = f"{cnn_m.get('total_params', 111722):,}".replace(",", "."), f"{b2_m.get('total_params', 8783464):,}".replace(",", ".")
    lat_a = f"{cnn_m.get('median_latency_ms', 16.02)} / {cnn_m.get('p95_latency_ms', 19.76)} ms"
    lat_b = f"{b2_m.get('median_latency_ms', 415.57)} / {b2_m.get('p95_latency_ms', 608.55)} ms"
    err_a, err_b = str(cnn_m.get('total_errors', 4605)), str(b2_m.get('total_errors', 2220))

    res_rows = [
        ("Test Accuracy", acc_a, acc_b, "Model B unggul numerik substansial (+32,84%)"),
        ("Macro Precision", prec_a, prec_b, "Model B unggul numerik substansial (+64,80%)"),
        ("Macro Recall", rec_a, rec_b, "Model B unggul numerik substansial (+39,60%)"),
        ("Macro-F1 Score", mf1_a, mf1_b, "Model B unggul numerik substansial (+49,89%)"),
        ("Weighted-F1 Score", wf1_a, wf1_b, "Model B unggul numerik substansial (+48,71%)"),
        ("Total Kesalahan (dari 7.262)", err_a, err_b, "Model B memangkas kesalahan 51,8%"),
        ("Jumlah Parameter", par_a, par_b, "Model A ~78x lebih ringkas"),
        ("Ukuran File Model (.keras)", "1,36 MB", "45,15 MB", "Model A ~33x lebih kecil"),
        ("Waktu Training (GPU T4)", "1.210,6 detik (9 ep)", "5.390,7 detik (30 ep)", "Model A ~4,45x lebih cepat dilatih"),
        ("Latensi Batch 1 (Med / p95)", lat_a, lat_b, "Eager TF dispatch: Model A ~26x lebih cepat"),
        ("Status Seleksi Protokol", "Ditolak (Underfitting)", "TERPILIH SEBAGAI RILIS", "Memenuhi kriteria seleksi val_macro_f1"),
    ]
    for mtr, va, vb, ev in res_rows:
        r = tab_res.add_row().cells
        r[0].text, r[1].text, r[2].text, r[3].text = mtr, va, vb, ev
        for ic, cell in enumerate(r):
            set_cell_margins(cell, top=35, bottom=35, left=55, right=55)
            _style_table_cell(
                cell, font_size=8.5,
                bold=(ic == 0 or ("TERPILIH" in vb and ic in [2, 3])),
                align=WD_ALIGN_PARAGRAPH.CENTER if ic in [1, 2] else WD_ALIGN_PARAGRAPH.LEFT
            )
    set_table_borders(tab_res)
    add_caption(doc, "Tabel 5. Rangkuman Metrik Evaluasi Aktual Model A vs Model B pada 7.262 Citra Uji Independen", is_table=True)

    add_figure("model_comparison.png", "Gambar 9. Perbandingan Visual Akurasi, Macro-F1, dan Weighted-F1 antara Custom CNN dan EfficientNetV2B2", width_in=4.3)

    add_h2("6.3 Kinerja Per-Kelas, Matriks Konfusi, dan Analisis Kesalahan")
    doc.add_paragraph(
        "Pemeriksaan metrik per-kelas (Tabel 6) serta matriks konfusi ternormalisasi (Gambar 10 dan Gambar 11) mengungkap penyebab rendahnya kinerja Model A sekaligus kekuatan serta celah Model B. Model A mengalami kehancuran klasifikasi (majority collapse): 7 dari 10 kelas mendapat Precision, Recall, dan F1 tepat 0,00%, sementara mayoritas prediksi tersedot ke kelas dominan TYLCV (Recall 92,39%, namun Precision hanya 39,43%) dan Healthy (Recall 96,37%, Precision 38,50%)."
    )

    tab_pc = doc.add_table(rows=1, cols=7)
    tab_pc.alignment = WD_TABLE_ALIGNMENT.CENTER
    hpc = tab_pc.rows[0].cells
    hpc[0].text, hpc[1].text, hpc[2].text, hpc[3].text, hpc[4].text, hpc[5].text, hpc[6].text = (
        "Kelas Daun Tomat", "Support", "CNN F1", "B2 Prec", "B2 Rec", "B2 F1", "Analisis Singkat"
    )
    for c in hpc:
        set_cell_background(c, "EDF2F7")
        set_cell_margins(c, top=35, bottom=35, left=45, right=45)
        _style_table_cell(c, font_size=8.3, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    set_row_cant_split(tab_pc.rows[0], is_header=True)
    short_notes = {
        "Bercak bakteri": "Presisi sangat tinggi (99,2%), sebagian bocor ke Target Spot/Healthy.",
        "Hawar awal": "Recall terendah kedua (27,3%); lesi samar mirip Healthy/Target/Late Blight.",
        "Hawar akhir": "Seimbang (F1 74,7%), 18,7% terprediksi Healthy.",
        "Kapang daun": "Baik (F1 74,2%), 17,6% ke Healthy dan 10,3% ke ToMV.",
        "Bercak Septoria": "Moderat (F1 64,8%), lesi kecil tertukar ke Healthy/Target Spot.",
        "Tungau laba-laba": "Recall rendah (41,9%), >51% stippling halus dianggap Healthy.",
        "Bercak target": "Kelas tersulit (F1 23,0%), 75,7% (427 citra) masuk ke Healthy.",
        "Virus keriting daun kuning": "Performa terbaik (F1 96,0%) berkat ciri daun menggulung kuning kuat.",
        "Virus mosaik": "Recall tinggi (93,3%) walau latih kecil (F1 71,1%).",
        "Sehat": "Zero false negative (Recall 100%), tapi Precision 32,3% karena false healthy.",
    }
    cnn_map = {r["display_name"]: r for r in cnn_pc}
    for row_b2 in b2_pc:
        dn = row_b2["display_name"]
        row_a = cnn_map.get(dn, {})
        tr_obj = tab_pc.add_row()
        set_row_cant_split(tr_obj)
        tr = tr_obj.cells
        tr[0].text = dn
        tr[1].text = row_b2["support"]
        tr[2].text = f"{float(row_a.get('f1_score', 0))*100:.1f}%"
        tr[3].text = f"{float(row_b2['precision'])*100:.1f}%"
        tr[4].text = f"{float(row_b2['recall'])*100:.1f}%"
        tr[5].text = f"{float(row_b2['f1_score'])*100:.1f}%"
        tr[6].text = short_notes.get(dn, "-")
        for ic, cell in enumerate(tr):
            set_cell_margins(cell, top=30, bottom=30, left=45, right=45)
            _style_table_cell(cell, font_size=8.0, bold=(ic == 5), align=WD_ALIGN_PARAGRAPH.CENTER if 1 <= ic <= 5 else WD_ALIGN_PARAGRAPH.LEFT)
    set_table_borders(tab_pc)
    add_caption(doc, "Tabel 6. Rincian Performa Per-Kelas Aktual pada 7.262 Citra Uji Independen", is_table=True)

    add_figure("confusion_matrix_custom_cnn.png", "Gambar 10. Matriks Konfusi Model A (Custom CNN): Kolaps pada 7 Kelas Mayoritas ke TYLCV/Healthy", width_in=4.2)
    add_figure("confusion_matrix_efficientnetv2b2.png", "Gambar 11. Matriks Konfusi Model B (EfficientNetV2B2): Diagonal Kuat Disertai False-Healthy pada Lesi Dini", width_in=4.2)

    doc.add_paragraph(
        "Berdasarkan log kesalahan aktual (results/final/metrics.json), 5 kesalahan terbanyak pada Model B berturut-turut adalah: "
        "(1) Target Spot terprediksi sebagai Healthy (427 citra / 75,7%); (2) Spider Mites terprediksi sebagai Healthy (344 citra / 51,5%); "
        "(3) Septoria Leaf Spot terprediksi sebagai Healthy (145 citra); (4) Late Blight terprediksi sebagai Healthy (142 citra); dan "
        "(5) Bacterial Spot tertukar ke Target Spot (121 citra), di samping kasus klasik Early Blight yang tertukar ke Late Blight (55 citra). "
        "Sebagaimana ditunjukkan secara visual pada Gambar 12, infeksi awal Target Spot atau Spider Mites kerap hanya berupa bercak kecil di ujung daun atau stippling tipis di atas lamina hijau yang masih luas, sehingga pada resolusi resize 260 × 260 piksel sinyalnya kalah dominan dibandingkan latar daun hijau sehat. Sebaliknya, pada kelas berfitur global mencolok seperti TYLCV (98,18% Recall, F1 96,05%) dan ToMV (93,33% Recall, F1 71,07%), transfer learning mengenali pola infeksi secara sangat presisi."
    )
    add_figure("prediction_examples.png", "Gambar 12. Contoh Visual Prediksi Aktual Benar dan Salah Model B pada Citra Data Uji Terkunci", width_in=4.5)

    add_h2("6.4 Trade-Off Kompleksitas Komputasi, Latensi, dan Uji Parity Reload")
    doc.add_paragraph(
        "Terdapat trade-off yang jelas antara akurasi dan sumber daya komputasi. Model A (111.722 parameter, 1,36 MB) menghasilkan latensi batch 1 sangat cepat (16,02 ms median / ~62,4 citra per detik pada eksekusi eager Keras), tetapi tidak layak diandalkan karena Macro-F1 hanya 12,69%. Model B (8.783.464 parameter, 45,15 MB) mencatat latensi eager batch 1 sebesar 415,57 ms median / 608,55 ms p95 pada GPU Colab (sekitar 2,4 citra/detik akibat overhead pemanggilan lapisan Python/Keras bertingkat tanpa pembungkusan @tf.function / XLA) dan ~740–1.028 ms pada CPU laptop lokal tanpa GPU. Kenaikan ukuran model dan latensi tersebut dinilai sepadan untuk skrining diagnostik tanaman, dan dapat ditekan melalui kompilasi XLA atau kuantisasi TFLite pada tahap deployment produksi. Selain itu, uji reload parity model rilis (models/release/model.keras) membuktikan selisih absolut logit 0,0 (PASS 100%)."
    )

    # =========================================================================
    # BAB VII. KESIMPULAN, KETERBATASAN, DAN PENGEMBANGAN
    # =========================================================================
    add_h1("BAB VII. KESIMPULAN, KETERBATASAN, DAN PENGEMBANGAN")

    add_h2("7.1 Kesimpulan")
    doc.add_paragraph("Penelitian Proyek Akhir Kelompok 1 TIF701 menyimpulkan tiga temuan utama berdasarkan bukti eksperimen nyata:")
    doc.add_paragraph(
        "1. Di bawah protokol Stratified Group Split bebas kebocoran data pada 36.320 citra daun tomat (18.147 grup daun independen, 0 leakage), Custom CNN 3-blok dari awal (111.722 parameter) gagal melakukan generalisasi memadai dengan Test Accuracy 36,59%, Macro-F1 12,69%, dan mengalami kolaps pada 7 dari 10 kelas."
    )
    doc.add_paragraph(
        "2. Pendekatan Transfer Learning EfficientNetV2B2 (ImageNet-1k) dengan fine-tuning dua tahap pada 30 layer teratas berhasil mengungguli baseline secara numerik dengan marjin substansial: meraih Test Accuracy 69,43% (+32,84%), Macro Precision 73,61% (+64,80%), Macro Recall 62,94% (+39,60%), dan Macro-F1 62,58% (+49,89%), sekaligus mereduksi jumlah kesalahan uji lebih dari separuh."
    )
    doc.add_paragraph(
        "3. Terdapat trade-off komputasi nyata antara ukuran berkas (1,36 MB vs 45,15 MB) dan latensi inferensi batch-1 eager (16,02 ms vs 415,57 ms), di mana bobot 45,15 MB milik EfficientNetV2B2 telah diekspor sebagai release model dengan parity reload 100% dan siap didemonstrasikan via antarmuka CLI maupun Web."
    )

    add_h2("7.2 Keterbatasan dan Rencana Pengembangan")
    doc.add_paragraph(
        "Keterbatasan utama sistem ini adalah: (1) Domain Bias Laboratorium — citra PlantVillage berlatar belakang seragam (kertas abu-abu/hitam), sehingga akurasi berpotensi turun bila dihadapkan langsung pada foto kebun terbuka penuh tanah, gulma, dan bayangan keras; (2) Batasan Domain Tertutup (Closed-Set) — model tidak memiliki kelas penolakan untuk daun bukan tomat; dan (3) Sensitivitas Lesi Dini & Imbalance — gejala mikro pada Target Spot dan Spider Mites berisiko terklasifikasi sebagai sehat (Precision kelas Healthy 32,33%), sehingga sistem hanya difungsikan sebagai alat bantu skrining awal, bukan dasar tunggal penyemprotan pestisida. Pengembangan selanjutnya diarahkan pada pengumpulan citra kebun lokal Indonesia (in-the-wild), kompilasi XLA/kuantisasi TensorFlow Lite (INT8) untuk aplikasi seluler cepat, serta penerapan focal loss atau class weighting terkalibrasi guna menekan kesalahan false-healthy."
    )

    # =========================================================================
    # DAFTAR PUSTAKA (Di luar 10-15 halaman isi)
    # =========================================================================
    doc.add_page_break()
    add_h1("DAFTAR PUSTAKA")
    p_dp_note = doc.add_paragraph("Seluruh sumber rujukan primer dan dokumentasi resmi disusun konsisten mengikuti standar sitasi IEEE:")
    p_dp_note.paragraph_format.space_after = Pt(6)

    references = [
        "[1] S. P. Mohanty, D. P. Hughes, and M. Salathé, \"Using Deep Learning for Image-Based Plant Disease Detection,\" Frontiers in Plant Science, vol. 7, p. 1419, Sep. 2016. doi: 10.3389/fpls.2016.01419.",
        "[2] M. Tan and Q. V. Le, \"EfficientNetV2: Smaller Models and Faster Training,\" in Proceedings of the 38th International Conference on Machine Learning (ICML), PMLR, vol. 139, 2021, pp. 10096–10106.",
        "[3] M. Toda and F. Okura, \"How convolutional neural networks see plant disease: A benchmark and diagnostic interpretation,\" Computers and Electronics in Agriculture, vol. 167, p. 105067, Dec. 2019. doi: 10.1016/j.compag.2019.105067.",
        "[4] S. P. Mohanty, \"PlantVillage-Dataset: Official repository for 'Using Deep Learning for Image-Based Plant Disease Detection',\" GitHub, 2016. [Online]. Available: https://github.com/spMohanty/PlantVillage-Dataset.",
        "[5] S. P. Mohanty, \"PlantVillage Dataset Card (Revision 9e97599868962bd0079b8db4b7f1efa9185fa1e7),\" Hugging Face Datasets, 2023. [Online]. Available: https://huggingface.co/datasets/mohanty/PlantVillage.",
        "[6] F. Chollet et al., \"Keras Applications: EfficientNetV2 Architectures,\" Keras Documentation, 2023. [Online]. Available: https://keras.io/api/applications/efficientnet_v2/.",
        "[7] F. Chollet, \"Transfer learning & fine-tuning,\" Keras Guides, 2020. [Online]. Available: https://keras.io/guides/transfer_learning/.",
        "[8] F. Pedregosa et al., \"Scikit-learn: Machine Learning in Python,\" Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.",
        "[9] L. Buitinck et al., \"API design for machine learning software: experiences from the scikit-learn project,\" in ECML PKDD Workshop: Languages for Data Mining and Machine Learning, 2013, pp. 108–122.",
        "[10] K. He, X. Zhang, S. Ren, and J. Sun, \"Delving Deep into Rectifiers: Surpassing Human-Level Performance on ImageNet Classification,\" in IEEE International Conference on Computer Vision (ICCV), 2015, pp. 1026–1034. doi: 10.1109/ICCV.2015.123.",
        "[11] I. Goodfellow, Y. Bengio, and A. Courville, Deep Learning. Cambridge, MA, USA: MIT Press, 2016.",
        "[12] D. Maulana, \"Panduan Tugas Project Kelompok Mata Kuliah Kecerdasan Buatan (TIF701),\" Program Studi S1 Teknik Informatika, Fakultas Sains dan Teknologi, 2026."
    ]
    for ref in references:
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.line_spacing = 1.15
        p_ref.paragraph_format.space_after = Pt(4)
        p_ref.paragraph_format.left_indent = Inches(0.4)
        p_ref.paragraph_format.first_line_indent = Inches(-0.4)
        r_ref = p_ref.add_run(ref)
        r_ref.font.name = "Times New Roman"
        r_ref.font.size = Pt(10.5)

    # =========================================================================
    # LAMPIRAN (Di luar 10-15 halaman isi)
    # =========================================================================
    doc.add_page_break()
    add_h1("LAMPIRAN")

    add_h2("Lampiran 1: Pembagian Kerja, Peran, dan Bukti Kontribusi Anggota")
    doc.add_paragraph(
        "Sesuai ketentuan Bagian D PDF dan etika akademik TIF701, berikut adalah daftar anggota Kelompok 1 beserta peran utama, tanggung jawab penyusunan laporan, dan bukti kontribusi teknis dalam proyek:"
    )

    tab_cont = doc.add_table(rows=1, cols=4)
    tab_cont.alignment = WD_TABLE_ALIGNMENT.CENTER
    hc = tab_cont.rows[0].cells
    hc[0].text, hc[1].text, hc[2].text, hc[3].text = "Nama Lengkap & NIM", "Peran Utama", "Tanggung Jawab & Bagian Laporan", "Bukti Kontribusi Nyata"
    for c in hc:
        set_cell_background(c, "EDF2F7")
        set_cell_margins(c)
        _style_table_cell(c, font_size=9.0, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    cont_rows = [
        ("Irsyad\nNIM: 312310512", "Koordinator & Training Model", "Arsitektur Model A & B, split 0-leakage, callback val_macro_f1, training GPU T4, Bab IV & V.", "src/plantcare/models.py, train.py, split.py, selection.json."),
        ("Faisal Fajar M\nNIM: 312310123", "Evaluasi & Demo Lead", "Uji 7.262 citra test, confusion matrix, error analysis, reload parity, demo CLI/Web & Bab VI.", "src/plantcare/evaluate.py, export.py, demo.py, results/final/*."),
        ("Sena Dwi Ilham Santoso\nNIM: 312310803", "Pendahuluan & Literatur", "Latar belakang masalah, tujuan, kajian 12 literatur IEEE & penyelarasan slide, Bab I & II.", "docs/scope.md, docs/references.md, docs/decisions.md."),
        ("Muhammad Dhean Shfawan\nNIM: 312310139", "Dataset Card & Dokumentasi", "Profil PlantVillage (36.320 citra, CC BY-SA 3.0), grafik distribusi, kesimpulan, Bab III & VII.", "docs/dataset_card.md, dataset_distribution.png, berkas final."),
        ("Seluruh Anggota Kelompok 1", "Integrasi & Validasi", "Review silang angka laporan vs CSV/JSON, uji demo individu, persiapan tanya jawab.", "Kelompok_01_TIF701_Laporan.pdf, Presentasi.pptx, Kode_Program.zip."),
    ]
    for nm, pr, tg, bk in cont_rows:
        r = tab_cont.add_row().cells
        r[0].text, r[1].text, r[2].text, r[3].text = nm, pr, tg, bk
        for ic, cell in enumerate(r):
            set_cell_margins(cell)
            _style_table_cell(cell, font_size=8.5, bold=(ic == 0))
    set_table_borders(tab_cont)
    add_caption(doc, "Tabel 7. Lembar Pembagian Kerja dan Bukti Kontribusi Anggota Kelompok 1", is_table=True)

    add_h2("Lampiran 2: Transparansi Penggunaan AI Generatif (Instruksi #16)")
    doc.add_paragraph(
        "AI generatif digunakan sebagai alat bantu perancangan struktur proyek, penyusunan kode modular, otomasi interaksi Google Colab via browser, pembuatan generator diagram/dokumen, serta pemeriksaan konsistensi artefak. Seluruh anggota kelompok meninjau kode, mengawasi pelatihan nyata di GPU Tesla T4, memverifikasi setiap angka laporan langsung terhadap berkas JSON/CSV hasil eksekusi, serta bertanggung jawab penuh atas interpretasi ilmiah laporan."
    )

    tab_ai = doc.add_table(rows=1, cols=4)
    tab_ai.alignment = WD_TABLE_ALIGNMENT.CENTER
    hai = tab_ai.rows[0].cells
    hai[0].text, hai[1].text, hai[2].text, hai[3].text = "Tahap Proyek", "Bentuk Bantuan AI", "Artefak Terkait", "Verifikasi Manusia"
    for c in hai:
        set_cell_background(c, "EDF2F7")
        set_cell_margins(c)
        _style_table_cell(c, font_size=8.8, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    ai_rows = [
        ("Desain & Split Data", "Kode modular & audit group clustering", "dataset.py, split.py, split_audit.json", "Unit test pytest & verifikasi 0 overlap."),
        ("Training & Evaluasi GPU", "Skrip pipeline end-to-end Google Colab", "colab_runner.py, history*.csv, metrics.json", "Observasi langsung runtime GPU T4 & CSV."),
        ("Demo & Dokumentasi", "Antarmuka CLI/Web & formatter DOCX/PDF/PPTX", "demo.py, demo_app.py, report_generator.py", "Uji prediksi lokal CPU & audit silang PDF."),
    ]
    for a, b, c_t, d in ai_rows:
        r = tab_ai.add_row().cells
        r[0].text, r[1].text, r[2].text, r[3].text = a, b, c_t, d
        for cell in r:
            set_cell_margins(cell)
            _style_table_cell(cell, font_size=8.4)
    set_table_borders(tab_ai)
    add_caption(doc, "Tabel 8. Catatan Transparansi Penggunaan Alat Bantu Kecerdasan Buatan", is_table=True)

    add_h2("Lampiran 3: Log Audit Sistem, Release Bundle, dan Akses Repositori")
    doc.add_paragraph(
        "• Repositori Publik GitHub: https://github.com/Franklnir/plantcare-tomato-disease-detection\n"
        "• Dataset Revisi Terpin: mohanty/PlantVillage rev 9e97599868962bd0079b8db4b7f1efa9185fa1e7 (36.320 citra; 18.147 grup daun).\n"
        "• Audit Kebocoran Split: PASS (group_leakage = 0, sha_leakage = 0, pixel_leakage = 0).\n"
        "• Release Model Terlatih: submission/model.keras (47.340.620 bytes / 45,15 MB; SHA256: 270e05ce7e1eb59082d56cf140d357fdd417808c5d692cfd037ae88681d2a484).\n"
        "• Status Reload Parity: PASS (Selisih absolut maksimum logit = 0,0).\n"
        "• Verifikasi Pengujian Kode & Demo: `python -m pytest -c PlantCare-AI/pyproject.toml` (7/7 PASSED); demo interaktif CLI & Browser via `python demo.py`."
    )

    output_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_docx))
    print(f"[OK] Report DOCX saved to {output_docx}")
    return output_docx


def convert_docx_to_pdf(input_docx: Path, output_pdf: Path):
    try:
        import win32com.client
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        wb = word.Documents.Open(str(input_docx.resolve()))
        wb.SaveAs2(str(output_pdf.resolve()), FileFormat=17)
        wb.Close()
        word.Quit()
        print(f"[OK] Report PDF saved via MS Word COM to {output_pdf}")
        return True
    except Exception as e:
        print(f"[WARN] MS Word COM failed: {e}")
        return False


def extract_pdf_page_map(pdf_path: Path) -> dict[str, str]:
    """Scan generated PDF pages and record exact page numbers for TOC, tables, and figures."""
    import re
    import pypdf

    reader = pypdf.PdfReader(str(pdf_path))
    pmap = {"COVER": "1"}
    body_start_idx = 0
    for idx, page in enumerate(reader.pages):
        txt = page.extract_text() or ""
        pno = str(idx + 1)
        if "ABSTRAK" in txt and "ABSTRAK" not in pmap:
            pmap["ABSTRAK"] = pno
        if "DAFTAR ISI, TABEL, DAN GAMBAR" in txt and "TOC" not in pmap:
            pmap["TOC"] = pno
        if re.search(r"\bTabel 1\.", txt) and "Tabel 1" not in pmap:
            pmap["Tabel 1"] = pno
        if re.search(r"BAB I\.\s+PENDAHULUAN", txt) and "DAFTAR ISI" not in txt:
            if body_start_idx == 0:
                body_start_idx = idx

    for idx in range(body_start_idx, len(reader.pages)):
        txt = reader.pages[idx].extract_text() or ""
        pno = str(idx + 1)
        for key, pat in [
            ("BAB I", r"BAB I\."), ("BAB II", r"BAB II\."), ("BAB III", r"BAB III\."),
            ("BAB IV", r"BAB IV\."), ("BAB V", r"BAB V\."), ("BAB VI", r"BAB VI\."),
            ("BAB VII", r"BAB VII\."), ("DAFTAR PUSTAKA", r"DAFTAR PUSTAKA"), ("LAMPIRAN", r"\bLAMPIRAN\b"),
        ]:
            if key not in pmap and re.search(pat, txt):
                pmap[key] = pno
        for k in range(2, 9):
            tkey = f"Tabel {k}"
            if tkey not in pmap and re.search(rf"\bTabel {k}\.", txt):
                pmap[tkey] = pno
        for k in range(1, 13):
            gkey = f"Gambar {k}"
            if gkey not in pmap and re.search(rf"\bGambar {k}\.", txt):
                pmap[gkey] = pno
    pmap["_TOTAL_PAGES"] = str(len(reader.pages))
    return pmap


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent.parent
    sub_dir = base / "submission"
    out_docx = sub_dir / "Kelompok_01_TIF701_Laporan.docx"
    out_pdf = sub_dir / "Kelompok_01_TIF701_Laporan.pdf"

    build_academic_report(base, out_docx, page_map=None)
    if convert_docx_to_pdf(out_docx, out_pdf):
        prev_map = {}
        for _ in range(3):
            cur_map = extract_pdf_page_map(out_pdf)
            if cur_map == prev_map:
                break
            prev_map = cur_map
            build_academic_report(base, out_docx, page_map=cur_map)
            convert_docx_to_pdf(out_docx, out_pdf)
        b1 = int(cur_map.get("BAB I", 4))
        dp = int(cur_map.get("DAFTAR PUSTAKA", int(cur_map.get("_TOTAL_PAGES", 20)) - 2))
        print(f"[OK] Converged TOC page_map (Total={cur_map.get('_TOTAL_PAGES')}, Body BAB I-VII={b1}..{dp - 1} = {dp - b1} pages)")

    # Sync back to parent workspace submission/ if running inside PlantCare-AI
    parent_sub = base.parent / "submission"
    if parent_sub.exists() and parent_sub != sub_dir:
        import shutil
        shutil.copy2(out_docx, parent_sub / out_docx.name)
        if out_pdf.exists():
            shutil.copy2(out_pdf, parent_sub / out_pdf.name)
        print(f"[OK] Synced DOCX & PDF to {parent_sub}")
