"""
PlantCare-AI Cross-Viewer Presentation Deck Generator
Generates submission/Kelompok_01_TIF701_Presentasi.pptx

Key engineering guarantee:
- EVERY text element sets explicit run-level properties (<a:rPr>: font name, size, bold, RGB color)
  as well as paragraph defaults, preventing invisible headers or font-size fallback (18pt black)
  in PowerPoint, Google Slides, WPS Office, LibreOffice, EdLink, and IDE viewers.
- Clean 16:9 hierarchy, explicit word_wrap=True on every textbox, compact native tables,
  real leaf sample gallery, CLI terminal mockup, and IEEE figures/diagrams.
"""

import csv
import json
import shutil
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement

# Color System
NAVY = RGBColor(19, 41, 75)             # #13294B
NAVY_MID = RGBColor(30, 58, 95)         # #1E3A5F
EMERALD = RGBColor(15, 118, 110)        # #0F766E
EMERALD_BRIGHT = RGBColor(16, 185, 129) # #10B981
EMERALD_BG = RGBColor(236, 253, 245)    # #ECFDF5
AMBER = RGBColor(180, 83, 9)            # #B45309
AMBER_BG = RGBColor(255, 251, 235)      # #FFFBEB
CRIMSON = RGBColor(153, 27, 27)         # #991B1B
GOLD = RGBColor(253, 224, 71)           # #FDE047
MINT_TEXT = RGBColor(167, 243, 208)     # #A7F3D0
BG_CANVAS = RGBColor(241, 245, 249)     # #F1F5F9
WHITE = RGBColor(255, 255, 255)
TEXT_DARK = RGBColor(15, 23, 42)        # #0F172A
TEXT_BODY = RGBColor(51, 65, 85)        # #334155
TEXT_MUTED = RGBColor(100, 116, 139)    # #64748B
BORDER_GRAY = RGBColor(203, 213, 225)   # #CBD5E1
TERM_BG = RGBColor(15, 23, 42)          # #0F172A


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def write_run(paragraph, text, font_name="Calibri", size=11, bold=False, italic=False, color=TEXT_DARK, align=None, space_before=None):
    """Write text with explicit run-level <a:rPr> styling so ALL PPTX viewers honor font, size, and color."""
    paragraph.text = ""
    if align is not None:
        paragraph.alignment = align
    if space_before is not None:
        paragraph.space_before = Pt(space_before)
    run = paragraph.add_run()
    run.text = str(text)
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return run


def add_rect(slide, left, top, width, height, fill_color=WHITE, border_color=None, border_pt=0.8, rounded=False):
    stype = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(stype, left, top, width, height)
    if rounded:
        try:
            shp.adjustments[0] = 0.06
        except Exception:
            pass
    if fill_color is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    else:
        shp.fill.background()
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    try:
        shp.shadow.inherit = False
    except Exception:
        pass
    return shp


def add_accent_card(slide, left, top, width, height, accent_color=NAVY, bg_color=WHITE, top_bar=False):
    card = add_rect(slide, left, top, width, height, fill_color=bg_color, border_color=BORDER_GRAY, border_pt=0.9)
    if top_bar:
        add_rect(slide, left, top, width, Inches(0.065), fill_color=accent_color, border_color=None)
    else:
        add_rect(slide, left, top, Inches(0.065), height, fill_color=accent_color, border_color=None)
    return card


def add_textbox_lines(slide, left, top, width, height, lines_spec, valign=MSO_ANCHOR.TOP):
    """Create textbox with word_wrap=True and explicit <a:rPr> on every line.
    lines_spec: list of dicts with keys: text, font, size, bold, italic, color, align, space_before
    """
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    for idx, spec in enumerate(lines_spec):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        write_run(
            p,
            spec["text"],
            font_name=spec.get("font", "Calibri"),
            size=spec.get("size", 10.5),
            bold=spec.get("bold", False),
            italic=spec.get("italic", False),
            color=spec.get("color", TEXT_BODY),
            align=spec.get("align", PP_ALIGN.LEFT),
            space_before=spec.get("space_before", 0 if idx == 0 else 4),
        )
    return tb


def add_bullets(slide, left, top, width, height, heading, items, head_color=NAVY, head_size=12.5, body_size=10.2, space_pt=4.0):
    specs = []
    if heading:
        specs.append({"text": heading, "font": "Arial", "size": head_size, "bold": True, "color": head_color, "space_before": 0})
    for idx, it in enumerate(items):
        specs.append({
            "text": it,
            "font": "Calibri",
            "size": body_size,
            "bold": False,
            "color": TEXT_BODY,
            "space_before": (space_pt if (heading or idx > 0) else 0),
        })
    return add_textbox_lines(slide, left, top, width, height, specs)


def add_chrome(slide, title, subtitle_tag, slide_num, total_slides=12):
    set_bg(slide, BG_CANVAS)
    # Top Navy Banner + Emerald Bottom Trim
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(1.06), fill_color=NAVY)
    add_rect(slide, Inches(0), Inches(1.06), Inches(13.333), Inches(0.045), fill_color=EMERALD_BRIGHT)

    # Category tag & Main Title cleanly framed inside banner
    add_textbox_lines(slide, Inches(0.55), Inches(0.14), Inches(11.1), Inches(0.28), [{
        "text": f"KELOMPOK 1  •  TIF701 KECERDASAN BUATAN  •  {subtitle_tag.upper()}",
        "font": "Calibri", "size": 10.5, "bold": True, "color": GOLD
    }], valign=MSO_ANCHOR.MIDDLE)

    add_textbox_lines(slide, Inches(0.55), Inches(0.42), Inches(11.2), Inches(0.56), [{
        "text": title,
        "font": "Arial", "size": 20.0, "bold": True, "color": WHITE
    }], valign=MSO_ANCHOR.MIDDLE)

    # Slide Number Badge (Right)
    add_rect(slide, Inches(11.98), Inches(0.29), Inches(0.92), Inches(0.48), fill_color=NAVY_MID, border_color=EMERALD_BRIGHT, border_pt=1.2, rounded=True)
    add_textbox_lines(slide, Inches(11.98), Inches(0.29), Inches(0.92), Inches(0.48), [{
        "text": f"{slide_num:02d} / {total_slides:02d}",
        "font": "Calibri", "size": 11.5, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER
    }], valign=MSO_ANCHOR.MIDDLE)

    # Footer Strip
    add_rect(slide, Inches(0.55), Inches(7.13), Inches(12.23), Inches(0.015), fill_color=BORDER_GRAY)
    add_textbox_lines(slide, Inches(0.55), Inches(7.18), Inches(7.8), Inches(0.25), [{
        "text": "PlantCare-AI  •  Klasifikasi Penyakit Daun Tomat (Custom CNN vs EfficientNetV2B2)",
        "font": "Calibri", "size": 9.5, "color": TEXT_MUTED
    }], valign=MSO_ANCHOR.MIDDLE)
    add_textbox_lines(slide, Inches(8.4), Inches(7.18), Inches(4.38), Inches(0.25), [{
        "text": "PlantVillage (36.320 Citra)  •  Zero Data Leakage",
        "font": "Calibri", "size": 9.5, "bold": True, "color": EMERALD, "align": PP_ALIGN.RIGHT
    }], valign=MSO_ANCHOR.MIDDLE)


def _set_cell_border(cell, color_hex="CBD5E1", sz="6350"):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        existing = tcPr.find(f"{{{tcPr.nsmap['a']}}}{tag.split(':')[1]}")
        if existing is not None:
            tcPr.remove(existing)
        ln = OxmlElement(tag)
        ln.set("w", sz)
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        sf = OxmlElement("a:solidFill")
        clr = OxmlElement("a:srgbClr")
        clr.set("val", color_hex)
        sf.append(clr)
        ln.append(sf)
        tcPr.append(ln)


def style_table(table, col_widths, headers, rows_data, header_bg=NAVY, font_size=9.5, center_cols=None, highlight_col=None):
    center_cols = set(center_cols or [])
    for idx, w in enumerate(col_widths):
        table.columns[idx].width = Inches(w)

    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_bg
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = cell.margin_right = Inches(0.06)
        cell.margin_top = cell.margin_bottom = Inches(0.03)
        cell.text_frame.word_wrap = True
        _set_cell_border(cell, "FFFFFF", "6350")
        p = cell.text_frame.paragraphs[0]
        write_run(p, h_text, font_name="Calibri", size=font_size, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    for r_idx, row_vals in enumerate(rows_data, start=1):
        bg = WHITE if r_idx % 2 == 1 else RGBColor(248, 250, 252)
        for c_idx, val in enumerate(row_vals):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.025)
            cell.text_frame.word_wrap = True
            _set_cell_border(cell, "E2E8F0", "6350")

            lines = str(val).split("\n")
            is_bold = (c_idx == 0 or c_idx == highlight_col)
            txt_col = EMERALD if c_idx == highlight_col else TEXT_DARK
            al = PP_ALIGN.CENTER if c_idx in center_cols else PP_ALIGN.LEFT
            for l_idx, line_txt in enumerate(lines):
                p = cell.text_frame.paragraphs[0] if l_idx == 0 else cell.text_frame.add_paragraph()
                write_run(p, line_txt, font_name="Calibri", size=font_size, bold=is_bold, color=txt_col, align=al, space_before=1 if l_idx > 0 else 0)


def add_note(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build_presentation(base_dir: Path, output_pptx: Path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    res_dir = base_dir / "results" / "final"
    fig_dir = res_dir / "figures"
    samples_dir = base_dir / "demo_samples"
    if not samples_dir.exists():
        samples_dir = base_dir.parent / "demo_samples"

    def fig(name):
        p = fig_dir / name
        return str(p) if p.exists() else None

    def samp(name):
        p = samples_dir / name
        return str(p) if p.exists() else None

    metrics = json.load(open(res_dir / "metrics.json", "r", encoding="utf-8")) if (res_dir / "metrics.json").exists() else {}
    cnn_m = metrics.get("custom_cnn", {})
    b2_m = metrics.get("efficientnetv2b2", {})

    cnn_pc = list(csv.DictReader(open(res_dir / "custom_cnn_per_class.csv", encoding="utf-8"))) if (res_dir / "custom_cnn_per_class.csv").exists() else []
    b2_pc = list(csv.DictReader(open(res_dir / "efficientnetv2b2_per_class.csv", encoding="utf-8"))) if (res_dir / "efficientnetv2b2_per_class.csv").exists() else []

    acc_a, acc_b = f"{cnn_m.get('accuracy', 0.3659)*100:.2f}%", f"{b2_m.get('accuracy', 0.6943)*100:.2f}%"
    prec_a, prec_b = f"{cnn_m.get('macro_precision', 0.0881)*100:.2f}%", f"{b2_m.get('macro_precision', 0.7361)*100:.2f}%"
    rec_a, rec_b = f"{cnn_m.get('macro_recall', 0.2334)*100:.2f}%", f"{b2_m.get('macro_recall', 0.6294)*100:.2f}%"
    f1_a, f1_b = f"{cnn_m.get('macro_f1', 0.1269)*100:.2f}%", f"{b2_m.get('macro_f1', 0.6258)*100:.2f}%"
    wf1_a, wf1_b = f"{cnn_m.get('weighted_f1', 0.2145)*100:.2f}%", f"{b2_m.get('weighted_f1', 0.7016)*100:.2f}%"
    lat_a = f"{cnn_m.get('median_latency_ms', 16.02)} / {cnn_m.get('p95_latency_ms', 19.76)} ms"
    lat_b = f"{b2_m.get('median_latency_ms', 415.57)} / {b2_m.get('p95_latency_ms', 608.55)} ms"

    # =========================================================================
    # SLIDE 1: HERO COVER SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY)
    add_rect(s1, Inches(0), Inches(0), Inches(0.28), Inches(7.5), fill_color=EMERALD_BRIGHT)
    add_rect(s1, Inches(9.45), Inches(0), Inches(3.883), Inches(7.5), fill_color=NAVY_MID)
    add_rect(s1, Inches(9.45), Inches(0), Inches(0.05), Inches(7.5), fill_color=GOLD)

    add_rect(s1, Inches(0.75), Inches(0.55), Inches(5.65), Inches(0.42), fill_color=NAVY_MID, border_color=EMERALD_BRIGHT, border_pt=1.2, rounded=True)
    add_textbox_lines(s1, Inches(0.75), Inches(0.55), Inches(5.65), Inches(0.42), [{
        "text": "TIF701 KECERDASAN BUATAN (GASAL 2026/2027)  •  KELOMPOK 1",
        "font": "Calibri", "size": 10.8, "bold": True, "color": GOLD, "align": PP_ALIGN.CENTER
    }], valign=MSO_ANCHOR.MIDDLE)

    add_textbox_lines(s1, Inches(0.75), Inches(1.22), Inches(8.35), Inches(2.30), [
        {"text": "Klasifikasi Penyakit Daun Tanaman\nMenggunakan Convolutional Neural Network", "font": "Arial", "size": 27.5, "bold": True, "color": WHITE, "space_before": 0},
        {"text": "Studi Komparatif Custom CNN (From Scratch) vs EfficientNetV2B2 (Transfer Learning) dengan Protokol Anti-Data Leakage Group Split pada Citra Daun Tomat", "font": "Calibri", "size": 14.0, "color": MINT_TEXT, "space_before": 10},
    ])

    kpis_1 = [
        ("36.320 Citra", "10 Kelas PlantVillage"),
        ("0% Leakage", "18.147 Grup Independen"),
        (f"{acc_b} Akurasi", f"Macro-F1 {f1_b} (Test)"),
    ]
    for idx, (k_v, k_l) in enumerate(kpis_1):
        kx = Inches(0.75 + idx * 2.76)
        add_rect(s1, kx, Inches(3.75), Inches(2.56), Inches(0.92), fill_color=NAVY_MID, border_color=EMERALD_BRIGHT, border_pt=1.1, rounded=True)
        add_textbox_lines(s1, kx + Inches(0.15), Inches(3.80), Inches(2.26), Inches(0.82), [
            {"text": k_v, "font": "Arial", "size": 15.5, "bold": True, "color": WHITE, "space_before": 0},
            {"text": k_l, "font": "Calibri", "size": 10.5, "color": RGBColor(203, 213, 225), "space_before": 3},
        ], valign=MSO_ANCHOR.MIDDLE)

    add_rect(s1, Inches(0.75), Inches(4.94), Inches(8.25), Inches(2.05), fill_color=RGBColor(14, 30, 56), border_color=RGBColor(56, 94, 145), border_pt=1.0, rounded=True)
    add_textbox_lines(s1, Inches(0.98), Inches(5.06), Inches(7.80), Inches(1.82), [
        {"text": "Dosen Pengampu: Donny Maulana, S.Kom., M.M.S.I.   |   S1 Teknik Informatika", "font": "Calibri", "size": 11.5, "bold": True, "color": GOLD, "space_before": 0},
        {"text": "Anggota Kelompok 1:", "font": "Calibri", "size": 11.0, "bold": True, "color": WHITE, "space_before": 6},
        {"text": "• Irsyad — NIM 312310512 (Koordinator / Model & Training GPU)", "font": "Calibri", "size": 10.4, "color": RGBColor(226, 232, 240), "space_before": 3},
        {"text": "• Faisal Fajar M — NIM 312310123 (Evaluasi Metrik, QA & Demo)", "font": "Calibri", "size": 10.4, "color": RGBColor(226, 232, 240), "space_before": 2},
        {"text": "• Sena Dwi Ilham Santoso — NIM 312310803 (Pendahuluan & Literatur IEEE)", "font": "Calibri", "size": 10.4, "color": RGBColor(226, 232, 240), "space_before": 2},
        {"text": "• Muhammad Dhean Shfawan — NIM 312310139 (Profil Dataset & Dokumentasi)", "font": "Calibri", "size": 10.4, "color": RGBColor(226, 232, 240), "space_before": 2},
    ])

    add_textbox_lines(s1, Inches(9.65), Inches(0.42), Inches(3.45), Inches(0.35), [{
        "text": "SAMPEL CITRA PLANTVILLAGE", "font": "Calibri", "size": 11.0, "bold": True, "color": GOLD, "align": PP_ALIGN.CENTER
    }], valign=MSO_ANCHOR.MIDDLE)

    for idx, (sfile, slabel) in enumerate([("daun_sehat.jpg", "Daun Sehat (Healthy)"), ("hawar_akhir.jpg", "Hawar Akhir (Late Blight)"), ("virus_kuning_keriting.jpg", "Virus Keriting (TYLCV)")]):
        sy = Inches(0.92 + idx * 2.10)
        add_rect(s1, Inches(10.22), sy, Inches(2.30), Inches(1.92), fill_color=WHITE, border_color=EMERALD_BRIGHT, border_pt=1.2)
        if samp(sfile):
            s1.shapes.add_picture(samp(sfile), Inches(10.52), sy + Inches(0.08), width=Inches(1.70), height=Inches(1.48))
        add_textbox_lines(s1, Inches(10.22), sy + Inches(1.58), Inches(2.30), Inches(0.30), [{
            "text": slabel, "font": "Calibri", "size": 10.0, "bold": True, "color": NAVY, "align": PP_ALIGN.CENTER
        }], valign=MSO_ANCHOR.MIDDLE)

    add_note(s1, "Pembukaan presentasi Kelompok 1 TIF701: membandingkan Custom CNN from scratch vs EfficientNetV2B2 Transfer Learning pada 36.320 citra daun tomat bebas kebocoran data.")

    # =========================================================================
    # SLIDE 2: MASALAH, TUJUAN & RUANG LINGKUP + SAMPLE GALLERY
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, "Latar Belakang Masalah, Tujuan, & Ruang Lingkup", "Pendahuluan & Identifikasi Masalah", 2)

    pillars = [
        ("01", "Latar Belakang & Urgensi", AMBER, [
            "• Patogen foliar (jamur, bakteri, oomycete, tungau, virus) merusak jaringan fotosintesis tomat dan mengancam hasil panen.",
            "• Inspeksi visual manual bergantung pada pakar terbatas, lambat, serta rentan salah diagnosis karena gejala awal mirip.",
            "• Kekeliruan identifikasi berakibat pemakaian pestisida tidak tepat sasaran & biaya operasional tinggi."
        ]),
        ("02", "Tujuan & Pendekatan", NAVY, [
            "• Membangun & melatih dua model CNN nyata di GPU: Custom CNN (baseline scratch) vs EfficientNetV2B2 (Transfer Learning).",
            "• Menjamin kemurnian evaluasi uji melalui Stratified Group Split dengan audit nol kebocoran data.",
            "• Mengukur metrik lengkap pada 7.262 citra uji & menyediakan aplikasi demo CLI/Web interaktif."
        ]),
        ("03", "Batasan Ruang Lingkup", EMERALD, [
            "• Dataset resmi PlantVillage (rev 9e97599, CC BY-SA 3.0) khusus 10 kelas tomat varian warna (36.320 citra).",
            "• Kontrak input tunggal seragam: citra RGB 260×260 float32 dalam rentang [0, 255].",
            "• Seleksi model mutlak berbasis validation Macro-F1; domain closed-set untuk alat skrining awal edukasi."
        ]),
    ]
    for idx, (num, hdr, col, items) in enumerate(pillars):
        px = Inches(0.55 + idx * 4.18)
        add_accent_card(s2, px, Inches(1.26), Inches(3.90), Inches(3.65), accent_color=col, top_bar=True)
        circ = s2.shapes.add_shape(MSO_SHAPE.OVAL, px + Inches(0.20), Inches(1.46), Inches(0.46), Inches(0.46))
        circ.fill.solid(); circ.fill.fore_color.rgb = col; circ.line.fill.background()
        circ.text_frame.word_wrap = False; circ.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        circ.text_frame.margin_left = circ.text_frame.margin_right = circ.text_frame.margin_top = circ.text_frame.margin_bottom = 0
        write_run(circ.text_frame.paragraphs[0], num, font_name="Arial", size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

        add_textbox_lines(s2, px + Inches(0.76), Inches(1.48), Inches(2.96), Inches(0.42), [{
            "text": hdr, "font": "Arial", "size": 13.5, "bold": True, "color": col
        }], valign=MSO_ANCHOR.MIDDLE)
        add_bullets(s2, px + Inches(0.22), Inches(2.04), Inches(3.46), Inches(2.70), "", items, body_size=10.5, space_pt=6.0)

    add_accent_card(s2, Inches(0.55), Inches(5.08), Inches(12.23), Inches(1.90), accent_color=EMERALD, bg_color=WHITE)
    add_textbox_lines(s2, Inches(0.78), Inches(5.16), Inches(11.8), Inches(0.28), [{
        "text": "Contoh Variasi Morfologi Daun Tomat yang Diklasifikasikan (6 dari 10 Kelas Resmi PlantVillage):",
        "font": "Arial", "size": 11.0, "bold": True, "color": NAVY
    }])

    gallery = [
        ("daun_sehat.jpg", "Daun Sehat"),
        ("bercak_bakteri.jpg", "Bercak Bakteri"),
        ("hawar_awal.jpg", "Hawar Awal"),
        ("kapang_daun.jpg", "Kapang Daun"),
        ("bercak_septoria.jpg", "Bercak Septoria"),
        ("virus_mosaik.jpg", "Virus Mosaik"),
    ]
    for idx, (gf, gl) in enumerate(gallery):
        gx = Inches(0.85 + idx * 1.98)
        if samp(gf):
            s2.shapes.add_picture(samp(gf), gx + Inches(0.30), Inches(5.52), width=Inches(1.10), height=Inches(1.02))
        add_textbox_lines(s2, gx, Inches(6.60), Inches(1.70), Inches(0.28), [{
            "text": gl, "font": "Calibri", "size": 10.0, "bold": True, "color": TEXT_BODY, "align": PP_ALIGN.CENTER
        }], valign=MSO_ANCHOR.MIDDLE)

    add_note(s2, "Menjelaskan urgensi agronomis, rumusan tujuan eksperimen, serta memperlihatkan secara visual contoh morfologi daun tomat.")

    # =========================================================================
    # SLIDE 3: DATASET, ANTI-DATA LEAKAGE SPLIT & PREPROCESSING
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3, "Dataset PlantVillage, Split Anti-Kebocoran, & Pra-pemrosesan", "Dataset & Pra-Pemrosesan", 3)

    ds_kpis = [("36.320", "Total Citra"), ("18.147", "Grup Daun"), ("23.248", "Train (64%)"), ("5.810", "Val (16%)"), ("7.262", "Test (20%)")]
    for idx, (dv, dl) in enumerate(ds_kpis):
        dx = Inches(0.55 + idx * 1.24)
        col = EMERALD if idx in [1, 4] else NAVY
        add_accent_card(s3, dx, Inches(1.25), Inches(1.16), Inches(0.88), accent_color=col, top_bar=True)
        add_textbox_lines(s3, dx + Inches(0.04), Inches(1.36), Inches(1.08), Inches(0.70), [
            {"text": dv, "font": "Arial", "size": 13.5, "bold": True, "color": col, "align": PP_ALIGN.CENTER, "space_before": 0},
            {"text": dl, "font": "Calibri", "size": 9.0, "color": TEXT_MUTED, "align": PP_ALIGN.CENTER, "space_before": 2},
        ], valign=MSO_ANCHOR.MIDDLE)

    add_accent_card(s3, Inches(0.55), Inches(2.26), Inches(6.12), Inches(1.72), accent_color=EMERALD, bg_color=EMERALD_BG)
    add_bullets(s3, Inches(0.75), Inches(2.36), Inches(5.75), Inches(1.52), "Protokol Audit Zero Data Leakage (PASS 100%)", [
        "• Masalah Random Split: Foto berulang dari satu daun bocor ke train & test (akurasi semu >99%).",
        "• Solusi Kami: Connected Components (leaf_id + SHA256 + Pixel Hash) + StratifiedGroupKFold.",
        "• Hasil Audit (split_audit.json): group_leakage = 0, sha_leakage = 0, pixel_leakage = 0."
    ], head_color=EMERALD, head_size=12.0, body_size=10.0, space_pt=3.5)

    add_accent_card(s3, Inches(0.55), Inches(4.10), Inches(6.12), Inches(2.90), accent_color=NAVY)
    if fig("dataset_distribution.png"):
        s3.shapes.add_picture(fig("dataset_distribution.png"), Inches(1.30), Inches(4.16), height=Inches(2.76))

    add_accent_card(s3, Inches(6.85), Inches(1.25), Inches(5.93), Inches(5.75), accent_color=EMERALD, top_bar=True)
    if fig("preprocessing_samples.png"):
        s3.shapes.add_picture(fig("preprocessing_samples.png"), Inches(7.20), Inches(1.42), height=Inches(5.15))

    add_note(s3, "Kiri menyajikan audit 18.147 grup daun dan grafik ketidakseimbangan kelas. Kanan menampilkan contoh riil pra-pemrosesan 260x260 dan augmentasi TensorFlow/Keras.")

    # =========================================================================
    # SLIDE 4: DIAGRAM ALUR METODOLOGI END-TO-END
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, "Diagram Alur Metodologi End-to-End Sistem PlantCare-AI", "Perancangan Sistem", 4)

    add_accent_card(s4, Inches(0.55), Inches(1.24), Inches(12.23), Inches(4.98), accent_color=NAVY, top_bar=True)
    if fig("system_flowchart.png"):
        s4.shapes.add_picture(fig("system_flowchart.png"), Inches(1.80), Inches(1.35), height=Inches(4.78))

    phases = [
        ("Tahap 1: Data & Audit", "36.320 citra → 18.147 grup, 0 leakage"),
        ("Tahap 2: Training GPU", "Custom CNN vs EfficientNetV2B2 (T4)"),
        ("Tahap 3: Evaluasi Terkunci", "Seleksi val_macro_f1 → uji 7.262 citra"),
        ("Tahap 4: Release & Demo", "model.keras (parity 0,0) → CLI & Web"),
    ]
    for idx, (pt, pb) in enumerate(phases):
        px = Inches(0.55 + idx * 3.10)
        col = EMERALD if idx % 2 else NAVY
        add_accent_card(s4, px, Inches(6.34), Inches(2.93), Inches(0.68), accent_color=col, bg_color=WHITE)
        add_textbox_lines(s4, px + Inches(0.15), Inches(6.39), Inches(2.68), Inches(0.58), [
            {"text": pt, "font": "Arial", "size": 10.5, "bold": True, "color": col, "space_before": 0},
            {"text": pb, "font": "Calibri", "size": 9.3, "color": TEXT_BODY, "space_before": 2},
        ], valign=MSO_ANCHOR.MIDDLE)

    add_note(s4, "Memperlihatkan alur metodologis end-to-end sesuai standar ISO flowchart beserta garis isolasi anti-leakage menuju himpunan uji.")

    # =========================================================================
    # SLIDE 5: ARSITEKTUR NEURAL NETWORK (MODEL A VS MODEL B)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, "Arsitektur Dual Jaringan CNN: Custom CNN vs EfficientNetV2B2", "Perancangan Arsitektur Model", 5)

    add_accent_card(s5, Inches(0.55), Inches(1.25), Inches(8.65), Inches(5.75), accent_color=NAVY, top_bar=True)
    if fig("architecture_diagram.png"):
        s5.shapes.add_picture(fig("architecture_diagram.png"), Inches(0.70), Inches(1.50), width=Inches(8.35))

    add_accent_card(s5, Inches(9.38), Inches(1.25), Inches(3.40), Inches(2.75), accent_color=AMBER, bg_color=AMBER_BG)
    add_bullets(s5, Inches(9.58), Inches(1.38), Inches(3.05), Inches(2.48), "Model A: Custom CNN (Baseline)", [
        "• Bobot Awal: Acak (He Normal)",
        "• Struktur: 3 Blok Conv2D (32/64/128) + BN + ReLU + MaxPool(2×2)",
        "• Head: GAP → Dense(128) → Dropout(0,3) → Softmax(10)",
        "• Total Params: 111.722 (1,36 MB)",
        "• Peran: Menguji fitur dasar tanpa transfer."
    ], head_color=AMBER, head_size=12.0, body_size=9.9, space_pt=3.5)

    add_accent_card(s5, Inches(9.38), Inches(4.15), Inches(3.40), Inches(2.85), accent_color=EMERALD, bg_color=EMERALD_BG)
    add_bullets(s5, Inches(9.58), Inches(4.28), Inches(3.05), Inches(2.58), "Model B: EfficientNetV2B2 (Terpilih)", [
        "• Bobot Awal: ImageNet-1k (1,28M citra)",
        "• Backbone: Fused-MBConv + MBConv + SE (349 layer internal)",
        "• Head: GAP(1408) → Dropout(0,3) → Softmax(10)",
        "• Total Params: 8.783.464 (45,15 MB)",
        "• Fine-Tuning: Top-30 layer dibuka, BatchNorm tetap frozen."
    ], head_color=EMERALD, head_size=12.0, body_size=9.9, space_pt=3.5)

    add_note(s5, "Menjelaskan perbedaan arsitektur dan dimensi tensor aktual: Custom CNN 3-blok vs EfficientNetV2B2 dengan fine-tuning 30 layer teratas.")

    # =========================================================================
    # SLIDE 6: IMPLEMENTASI & KURVA PELATIHAN GPU T4
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, "Skenario Pelatihan GPU Tesla T4 & Dinamika Konvergensi", "Implementasi & Eksperimen", 6)

    add_accent_card(s6, Inches(0.55), Inches(1.25), Inches(4.75), Inches(3.55), accent_color=NAVY, top_bar=True)
    add_textbox_lines(s6, Inches(0.75), Inches(1.38), Inches(4.35), Inches(0.30), [{
        "text": "Spesifikasi Lingkungan & Hiperparameter", "font": "Arial", "size": 12.2, "bold": True, "color": NAVY
    }])

    t6_shape = s6.shapes.add_table(7, 2, Inches(0.72), Inches(1.75), Inches(4.42), Inches(2.90))
    style_table(
        t6_shape.table,
        [1.70, 2.72],
        ["Komponen", "Konfigurasi Aktual"],
        [
            ["Hardware GPU", "NVIDIA Tesla T4 (16 GB VRAM)"],
            ["Framework", "TensorFlow 2.21.0 / Keras 3 / CUDA 13"],
            ["Loss & Optimizer", "Sparse Cat. Crossentropy; Adam"],
            ["Batch / Seed", "16 citra / Random Seed = 42"],
            ["Model A (CNN)", "LR 1e-3, stop Epoch 9 (EarlyStopping)"],
            ["Model B (B2)", "10 ep Head (1e-3) + 20 ep FT (1e-5)"],
        ],
        font_size=9.3
    )

    add_accent_card(s6, Inches(0.55), Inches(4.95), Inches(4.75), Inches(2.05), accent_color=EMERALD, bg_color=EMERALD_BG)
    add_bullets(s6, Inches(0.75), Inches(5.06), Inches(4.38), Inches(1.85), "Hasil Validasi & Penguncian Seleksi", [
        "• Model A: val_loss berosilasi (8,22–17,57); best val_macro_f1 = 0,1266 (di Epoch ke-4).",
        "• Model B Fase 1: val_macro_f1 naik 0,1452 → 0,3174.",
        "• Model B Fase 2: puncak val_macro_f1 = 0,6250 (val_acc 69,43%, val_loss 1,0448).",
        "• Seleksi Terkunci: EfficientNetV2B2 (selection.json)."
    ], head_color=EMERALD, head_size=11.8, body_size=9.7, space_pt=3.2)

    add_accent_card(s6, Inches(5.48), Inches(1.25), Inches(7.30), Inches(2.78), accent_color=AMBER)
    if fig("training_curves_custom_cnn.png"):
        s6.shapes.add_picture(fig("training_curves_custom_cnn.png"), Inches(5.72), Inches(1.33), width=Inches(6.85))

    add_accent_card(s6, Inches(5.48), Inches(4.18), Inches(7.30), Inches(2.82), accent_color=EMERALD)
    if fig("training_curves_efficientnetv2b2.png"):
        s6.shapes.add_picture(fig("training_curves_efficientnetv2b2.png"), Inches(5.72), Inches(4.26), width=Inches(6.85))

    add_note(s6, "Kurva training riil menunjukkan Custom CNN overfit cepat di data latih sementara validasi stagnan. Sebaliknya EfficientNetV2B2 terus membaik stabil di fase fine-tuning.")

    # =========================================================================
    # SLIDE 7: HASIL KOMPARATIF PADA DATA UJI TERKUNCI (N = 7.262)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, "Hasil Evaluasi Komparatif pada Data Uji Terkunci (N = 7.262)", "Hasil & Evaluasi Kuantitatif", 7)

    kpi_cards_7 = [
        ("Test Accuracy", acc_b, f"CNN: {acc_a} (+32,84%)", EMERALD),
        ("Macro Precision", prec_b, f"CNN: {prec_a} (+64,80%)", NAVY),
        ("Macro Recall", rec_b, f"CNN: {rec_a} (+39,60%)", NAVY),
        ("Macro-F1 Score", f1_b, f"CNN: {f1_a} (+49,89%)", EMERALD),
        ("Reduksi Error", "2.220", "vs CNN: 4.605 (-51,8%)", AMBER),
    ]
    for idx, (kt, kv, ks, kc) in enumerate(kpi_cards_7):
        kx = Inches(0.55 + idx * 2.48)
        add_accent_card(s7, kx, Inches(1.24), Inches(2.30), Inches(1.32), accent_color=kc, top_bar=True)
        add_textbox_lines(s7, kx + Inches(0.12), Inches(1.36), Inches(2.06), Inches(1.10), [
            {"text": kt, "font": "Calibri", "size": 10.5, "bold": True, "color": TEXT_MUTED, "space_before": 0},
            {"text": kv, "font": "Arial", "size": 20.5, "bold": True, "color": kc, "space_before": 2},
            {"text": ks, "font": "Calibri", "size": 9.8, "bold": True, "color": TEXT_BODY, "space_before": 2},
        ], valign=MSO_ANCHOR.MIDDLE)

    add_accent_card(s7, Inches(0.55), Inches(2.74), Inches(6.65), Inches(4.26), accent_color=NAVY)
    add_textbox_lines(s7, Inches(0.75), Inches(2.86), Inches(6.25), Inches(0.30), [{
        "text": "Tabel Perbandingan Resmi (comparison.csv & metrics.json)", "font": "Arial", "size": 11.5, "bold": True, "color": NAVY
    }])

    t7_shape = s7.shapes.add_table(9, 4, Inches(0.75), Inches(3.24), Inches(6.25), Inches(3.55))
    style_table(
        t7_shape.table,
        [1.90, 1.35, 1.55, 1.45],
        ["Metrik Uji", "Custom CNN", "EfficientNetV2B2", "Selisih / Catatan"],
        [
            ["Test Accuracy", acc_a, acc_b, "+32,84% (B2)"],
            ["Macro Precision", prec_a, prec_b, "+64,80% (B2)"],
            ["Macro Recall", rec_a, rec_b, "+39,60% (B2)"],
            ["Macro-F1 Score", f1_a, f1_b, "+49,89% (B2)"],
            ["Weighted-F1", wf1_a, wf1_b, "+48,71% (B2)"],
            ["Total Kesalahan", "4.605", "2.220", "-51,8% Error"],
            ["Parameter / File", "111.722 / 1,36MB", "8.783.464 / 45,15MB", "CNN 33× lebih kecil"],
            ["Keputusan Seleksi", "Ditolak (Baseline)", "TERPILIH RILIS", "Lulus Validasi"],
        ],
        font_size=9.1, center_cols=[1, 2], highlight_col=2
    )

    add_accent_card(s7, Inches(7.38), Inches(2.74), Inches(5.40), Inches(4.26), accent_color=EMERALD)
    if fig("model_comparison.png"):
        s7.shapes.add_picture(fig("model_comparison.png"), Inches(7.52), Inches(3.04), width=Inches(5.12))

    add_note(s7, "Ringkasan seluruh metrik wajib dari data uji 7.262 citra. EfficientNetV2B2 unggul secara numerik dengan marjin substansial di setiap metrik klasifikasi.")

    # =========================================================================
    # SLIDE 8: MATRIKS KONFUSI & KINERJA PER-KELAS 10 KATEGORI
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, "Matriks Konfusi 10×10 & Rincian Kinerja Per-Kelas", "Evaluasi Detail Per-Kelas", 8)

    add_accent_card(s8, Inches(0.55), Inches(1.25), Inches(5.85), Inches(5.75), accent_color=EMERALD, top_bar=True)
    if fig("confusion_matrix_efficientnetv2b2.png"):
        s8.shapes.add_picture(fig("confusion_matrix_efficientnetv2b2.png"), Inches(0.70), Inches(1.40), width=Inches(5.55))

    add_accent_card(s8, Inches(6.55), Inches(1.25), Inches(6.23), Inches(5.75), accent_color=NAVY, top_bar=True)
    add_textbox_lines(s8, Inches(6.75), Inches(1.38), Inches(5.85), Inches(0.30), [{
        "text": "Performa Aktual Per-Kelas (7.262 Citra Uji)", "font": "Arial", "size": 12.0, "bold": True, "color": NAVY
    }])

    cnn_map = {r["display_name"]: r for r in cnn_pc}
    pc_rows = []
    for rb in b2_pc:
        dn = rb["display_name"]
        ra = cnn_map.get(dn, {})
        pc_rows.append([
            dn.replace("Virus keriting daun kuning", "TYLCV (Virus Kuning)"),
            rb["support"],
            f"{float(ra.get('f1_score', 0))*100:.1f}%",
            f"{float(rb['precision'])*100:.1f}%",
            f"{float(rb['recall'])*100:.1f}%",
            f"{float(rb['f1_score'])*100:.1f}%"
        ])

    t8_shape = s8.shapes.add_table(len(pc_rows) + 1, 6, Inches(6.72), Inches(1.75), Inches(5.92), Inches(4.12))
    style_table(
        t8_shape.table,
        [2.02, 0.70, 0.75, 0.80, 0.80, 0.85],
        ["Kelas Daun Tomat", "Uji (N)", "CNN F1", "B2 Prec", "B2 Rec", "B2 F1"],
        pc_rows,
        font_size=8.8, center_cols=[1, 2, 3, 4, 5], highlight_col=5
    )

    add_rect(s8, Inches(6.72), Inches(6.00), Inches(5.92), Inches(0.84), fill_color=AMBER_BG, border_color=AMBER, border_pt=0.8)
    add_bullets(s8, Inches(6.86), Inches(6.07), Inches(5.65), Inches(0.72), "Temuan Kritis:", [
        "• Custom CNN kolaps total (F1 = 0,0%) pada 7 kelas awal karena didominasi fitur mayoritas.",
        "• Model B sangat kuat pada TYLCV (F1 96,0%), namun Target Spot sulit (F1 23,0%)."
    ], head_color=AMBER, head_size=10.2, body_size=9.2, space_pt=2.0)

    add_note(s8, "Menyajikan matriks konfusi lengkap Model B berdampingan dengan angka presisi/recall/F1 riil seluruh 10 kelas uji.")

    # =========================================================================
    # SLIDE 9: ANALISIS KESALAHAN (ERROR ANALYSIS) & CONTOH PREDIKSI
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, "Analisis Kesalahan (Error Analysis) & Sampel Prediksi Uji", "Interpretasi Kesalahan Prediksi", 9)

    add_accent_card(s9, Inches(0.55), Inches(1.25), Inches(6.45), Inches(5.75), accent_color=NAVY, top_bar=True)
    if fig("prediction_examples.png"):
        s9.shapes.add_picture(fig("prediction_examples.png"), Inches(0.75), Inches(1.40), height=Inches(5.45))

    add_accent_card(s9, Inches(7.18), Inches(1.25), Inches(5.60), Inches(3.22), accent_color=CRIMSON, top_bar=True)
    add_textbox_lines(s9, Inches(7.35), Inches(1.38), Inches(5.25), Inches(0.30), [{
        "text": "Top-5 Pasangan Kesalahan Model B (metrics.json)", "font": "Arial", "size": 11.5, "bold": True, "color": CRIMSON
    }])

    t9_shape = s9.shapes.add_table(6, 3, Inches(7.33), Inches(1.75), Inches(5.30), Inches(2.55))
    style_table(
        t9_shape.table,
        [2.35, 1.95, 1.00],
        ["Label Aktual (Ground Truth)", "Prediksi Model B", "Jumlah"],
        [
            ["Target Spot", "Healthy (Daun Sehat)", "427"],
            ["Spider Mites", "Healthy (Daun Sehat)", "344"],
            ["Septoria Leaf Spot", "Healthy (Daun Sehat)", "145"],
            ["Late Blight", "Healthy (Daun Sehat)", "142"],
            ["Bacterial Spot", "Target Spot", "121"],
        ],
        header_bg=CRIMSON, font_size=9.2, center_cols=[2]
    )

    add_accent_card(s9, Inches(7.18), Inches(4.62), Inches(5.60), Inches(2.38), accent_color=AMBER, bg_color=AMBER_BG)
    add_bullets(s9, Inches(7.38), Inches(4.74), Inches(5.22), Inches(2.15), "Akar Masalah Patologis & Teknis:", [
        "• Dominasi False-Healthy (Gbr 9c): Infeksi dini Target Spot & tungau berupa bintik minor (<10% luas daun), sehingga warna hijau sehat mendominasi saat resize 260×260 px.",
        "• Bias Precision Healthy (32,3%): Recall sehat mencapai 100%, namun banyak daun berbercak kecil tergolongkan ke kelas Healthy.",
        "• Konfusi Early → Late Blight (55 kasus): Bercak nekrotik cokelat tua saling berhimpitan."
    ], head_color=AMBER, head_size=11.5, body_size=9.7, space_pt=3.5)

    add_note(s9, "Error analysis faktual membuktikan mayoritas salah tebak berupa false-healthy pada gejala dini berarea sempit.")

    # =========================================================================
    # SLIDE 10: TRADE-OFF KOMPUTASI, PARITY RELOAD & DEMO INTERAKTIF
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, "Trade-Off Komputasi, Uji Parity, & Demonstrasi Sistem", "Efisiensi & Demonstrasi", 10)

    add_accent_card(s10, Inches(0.55), Inches(1.25), Inches(6.15), Inches(3.85), accent_color=NAVY, top_bar=True)
    add_textbox_lines(s10, Inches(0.75), Inches(1.38), Inches(5.75), Inches(0.30), [{
        "text": "Benchmark Komputasi & Verifikasi Integritas Release", "font": "Arial", "size": 12.0, "bold": True, "color": NAVY
    }])

    t10_shape = s10.shapes.add_table(7, 3, Inches(0.72), Inches(1.75), Inches(5.80), Inches(3.15))
    style_table(
        t10_shape.table,
        [2.05, 1.85, 1.90],
        ["Aspek Sistem", "Model A (CNN)", "Model B (B2 Rilis)"],
        [
            ["Jumlah Parameter", "111.722", "8.783.464"],
            ["Ukuran Bobot (.keras)", "1,36 MB", "45,15 MB"],
            ["Waktu Training (T4)", "1.210,6 dtk (9 ep)", "5.390,7 dtk (30 ep)"],
            ["Latensi Eager Colab*", lat_a, lat_b],
            ["Throughput Eager", "~62,4 citra/dtk", "~2,4 citra/dtk*"],
            ["Reload Parity & Tests", "Checkpoint OK", "Diff = 0,0 | Pytest 7/7"],
        ],
        font_size=9.1, center_cols=[1, 2], highlight_col=2
    )

    add_accent_card(s10, Inches(0.55), Inches(5.25), Inches(6.15), Inches(1.75), accent_color=AMBER, bg_color=AMBER_BG)
    add_bullets(s10, Inches(0.75), Inches(5.36), Inches(5.78), Inches(1.55), "*Catatan Teknis Latensi:", [
        "• Pengukuran batch-1 pada eager Keras tanpa @tf.function memiliki overhead pemanggilan lapisan dalam (415,57 ms GPU Colab; ~0,7–1,0 dtk CPU laptop).",
        "• Solusi Produksi: Kompilasi graf XLA & kuantisasi TFLite untuk memangkas latensi."
    ], head_color=AMBER, head_size=11.0, body_size=9.8, space_pt=3.2)

    add_rect(s10, Inches(6.90), Inches(1.25), Inches(5.88), Inches(4.55), fill_color=TERM_BG, border_color=EMERALD_BRIGHT, border_pt=1.2, rounded=True)
    add_rect(s10, Inches(6.90), Inches(1.25), Inches(5.88), Inches(0.36), fill_color=RGBColor(30, 41, 59))
    for i_d, dcol in enumerate([RGBColor(239, 68, 68), GOLD, EMERALD_BRIGHT]):
        dot = s10.shapes.add_shape(MSO_SHAPE.OVAL, Inches(7.08 + i_d * 0.22), Inches(1.36), Inches(0.14), Inches(0.14))
        dot.fill.solid(); dot.fill.fore_color.rgb = dcol; dot.line.fill.background()

    add_textbox_lines(s10, Inches(7.85), Inches(1.27), Inches(4.60), Inches(0.32), [{
        "text": "Terminal CLI Demo Utama  —  python demo.py",
        "font": "Consolas", "size": 9.5, "bold": True, "color": RGBColor(203, 213, 225)
    }], valign=MSO_ANCHOR.MIDDLE)

    add_textbox_lines(s10, Inches(7.10), Inches(1.74), Inches(5.50), Inches(3.92), [
        {"text": "C:\\PlantCare> python demo.py", "font": "Consolas", "size": 9.3, "bold": True, "color": GOLD, "space_before": 0},
        {"text": "=====================================================", "font": "Consolas", "size": 9.0, "color": EMERALD_BRIGHT, "space_before": 3},
        {"text": " PLANTCARE-AI: MENU DEMONSTRASI TERPADU (CLI & WEB)", "font": "Consolas", "size": 9.0, "bold": True, "color": WHITE, "space_before": 2},
        {"text": "=====================================================", "font": "Consolas", "size": 9.0, "color": EMERALD_BRIGHT, "space_before": 2},
        {"text": "[1] Uji Citra Sampel Asli PlantVillage (10 Kelas)", "font": "Consolas", "size": 9.0, "color": RGBColor(226, 232, 240), "space_before": 4},
        {"text": "[2] Uji Citra Daun Kustom / Mandiri", "font": "Consolas", "size": 9.0, "color": RGBColor(226, 232, 240), "space_before": 2},
        {"text": "[3] Uji Cepat Seluruh Sampel Demo (Tabel Batch)", "font": "Consolas", "size": 9.0, "color": RGBColor(226, 232, 240), "space_before": 2},
        {"text": "[4] Buka Antarmuka Web Interaktif (Browser App)", "font": "Consolas", "size": 9.0, "bold": True, "color": RGBColor(103, 232, 249), "space_before": 2},
        {"text": "[5] Lihat Informasi Model & Integritas Pengujian", "font": "Consolas", "size": 9.0, "color": RGBColor(226, 232, 240), "space_before": 2},
        {"text": "-----------------------------------------------------", "font": "Consolas", "size": 9.0, "color": TEXT_MUTED, "space_before": 4},
        {"text": "HASIL UJI NYATA (hawar_akhir.jpg):", "font": "Consolas", "size": 9.0, "bold": True, "color": EMERALD_BRIGHT, "space_before": 3},
        {"text": "• Diagnosis : Hawar Daun Akhir (Phytophthora)", "font": "Consolas", "size": 9.0, "color": WHITE, "space_before": 2},
        {"text": "• Keyakinan : 98,74% (Top-1) | Rekomendasi Lengkap", "font": "Consolas", "size": 9.0, "color": MINT_TEXT, "space_before": 2},
    ])

    add_accent_card(s10, Inches(6.90), Inches(5.92), Inches(5.88), Inches(1.08), accent_color=EMERALD, bg_color=EMERALD_BG)
    add_bullets(s10, Inches(7.10), Inches(6.00), Inches(5.52), Inches(0.95), "Mode Web App Opsional (demo_app.py):", [
        "• Dipilih langsung dari Menu [4] CLI; berjalan lokal di http://127.0.0.1:8501 dengan fitur drag-and-drop foto, 10 tombol sampel, bar probabilitas, dan saran penanganan."
    ], head_color=EMERALD, head_size=11.0, body_size=9.5, space_pt=2.5)

    add_note(s10, "Menampilkan metrik trade-off komputasi beserta mockup terminal demonstrasi `python demo.py` dan peluncuran Web App.")

    # =========================================================================
    # SLIDE 11: KESIMPULAN, KETERBATASAN & PENGEMBANGAN
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    add_chrome(s11, "Kesimpulan Utama, Keterbatasan, & Rencana Pengembangan", "Kesimpulan & Pengembangan", 11)

    concs = [
        ("01  Keunggulan Numerik", "+32,84% Acc", "EfficientNetV2B2 (69,43% / Macro-F1 62,58%) unggul substansial atas Custom CNN (36,59% / 12,69%).", EMERALD),
        ("02  Validitas Tanpa Kebocoran", "0 Leakage", "18.147 grup daun terisolasi penuh (Train 23.248 / Val 5.810 / Test 7.262); metrik mencerminkan generalisasi asli.", NAVY),
        ("03  Kesiapan Release", "Parity 0,0", "Bobot model.keras (45,15 MB) teruji identik saat di-reload dan siap didemokan via CLI/Web (pytest 7/7 lulus).", EMERALD),
    ]
    for idx, (ct, cv, cb, cc) in enumerate(concs):
        cx = Inches(0.55 + idx * 4.18)
        add_accent_card(s11, cx, Inches(1.25), Inches(3.90), Inches(2.22), accent_color=cc, top_bar=True)
        add_textbox_lines(s11, cx + Inches(0.18), Inches(1.40), Inches(3.55), Inches(1.94), [
            {"text": ct, "font": "Arial", "size": 12.0, "bold": True, "color": TEXT_MUTED, "space_before": 0},
            {"text": cv, "font": "Arial", "size": 22.0, "bold": True, "color": cc, "space_before": 3},
            {"text": cb, "font": "Calibri", "size": 10.5, "color": TEXT_BODY, "space_before": 5},
        ])

    add_accent_card(s11, Inches(0.55), Inches(3.65), Inches(5.95), Inches(3.35), accent_color=CRIMSON, bg_color=WHITE)
    add_bullets(s11, Inches(0.78), Inches(3.80), Inches(5.52), Inches(3.05), "Keterbatasan Model yang Diakui Secara Jujur", [
        "1. Bias Lingkungan Laboratorium: PlantVillage berlatar belakang seragam; akurasi berpotensi turun pada foto kebun terbuka dengan tanah, gulma, dan bayangan keras.",
        "2. Domain Tertutup (Closed-Set): Sistem hanya memetakan 10 kelas tomat dan belum memiliki kelas penolakan untuk daun tanaman lain.",
        "3. False-Healthy pada Lesi Mikro: Precision Healthy masih 32,3%; hasil hanya difungsikan untuk skrining awal edukasi, bukan dasar tunggal aplikasi pestisida."
    ], head_color=CRIMSON, head_size=12.8, body_size=10.4, space_pt=5.5)

    add_accent_card(s11, Inches(6.70), Inches(3.65), Inches(6.08), Inches(3.35), accent_color=NAVY, bg_color=WHITE)
    add_textbox_lines(s11, Inches(6.92), Inches(3.80), Inches(5.65), Inches(0.32), [{
        "text": "Peta Jalan Pengembangan Berikutnya (Roadmap)", "font": "Arial", "size": 12.8, "bold": True, "color": NAVY
    }])

    roadmap = [
        ("FASE 1  •  Pengayaan Domain Lapangan (In-the-Wild)", "Mengumpulkan citra daun tomat kebun petani lokal Indonesia dengan pencahayaan alami & latar kompleks."),
        ("FASE 2  •  Kompilasi XLA & Kuantisasi Edge TFLite INT8", "Memangkas overhead eager 415 ms dan ukuran 45,15 MB menjadi model mobile offline ultra-cepat."),
        ("FASE 3  •  Focal Loss & Penyeimbangan Lesi Mikro", "Meningkatkan sensitivitas kelas Target Spot & Spider Mites agar false-healthy turun drastis."),
    ]
    for idx, (rt_t, rt_b) in enumerate(roadmap):
        ry = Inches(4.24 + idx * 0.89)
        add_accent_card(s11, Inches(6.92), ry, Inches(5.64), Inches(0.79), accent_color=EMERALD if idx == 1 else NAVY, bg_color=BG_CANVAS)
        add_textbox_lines(s11, Inches(7.10), ry + Inches(0.06), Inches(5.32), Inches(0.67), [
            {"text": rt_t, "font": "Arial", "size": 10.5, "bold": True, "color": NAVY, "space_before": 0},
            {"text": rt_b, "font": "Calibri", "size": 9.5, "color": TEXT_BODY, "space_before": 2},
        ], valign=MSO_ANCHOR.MIDDLE)

    add_note(s11, "Merangkum tiga kesimpulan utama, memaparkan keterbatasan penelitian secara jujur sesuai rubrik dosen, serta menyajikan roadmap pengembangan.")

    # =========================================================================
    # SLIDE 12: KONTRIBUSI ANGGOTA, TRANSPARANSI AI & TANYA JAWAB
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    set_bg(s12, NAVY)
    add_rect(s12, Inches(0), Inches(0), Inches(0.28), Inches(7.5), fill_color=EMERALD_BRIGHT)

    add_textbox_lines(s12, Inches(0.70), Inches(0.40), Inches(11.9), Inches(0.80), [
        {"text": "Pembagian Tugas Kelompok 1, Transparansi AI, & Sesi Tanya Jawab", "font": "Arial", "size": 22.0, "bold": True, "color": WHITE, "space_before": 0},
        {"text": "Repositori Resmi: https://github.com/Franklnir/plantcare-tomato-disease-detection", "font": "Calibri", "size": 11.5, "color": MINT_TEXT, "space_before": 4},
    ])

    t12_shape = s12.shapes.add_table(5, 4, Inches(0.70), Inches(1.38), Inches(11.90), Inches(3.22))
    style_table(
        t12_shape.table,
        [2.75, 2.00, 3.85, 3.30],
        ["Nama Lengkap & NIM", "Peran Utama", "Tanggung Jawab & Bagian Laporan", "Bukti Kontribusi Nyata"],
        [
            ["Irsyad\nNIM: 312310512", "Koordinator & Training Model", "Arsitektur Custom CNN & EfficientNetV2B2, split 0-leakage, tuning GPU T4, Bab IV–V.", "models.py, train.py, split.py, history*.csv, selection.json"],
            ["Faisal Fajar M\nNIM: 312310123", "Evaluasi & Demo Lead", "Evaluasi 7.262 citra uji, confusion matrix, error analysis, demo CLI/Web & Bab VI.", "evaluate.py, export.py, demo.py, demo_app.py, results/final/*"],
            ["Sena Dwi Ilham Santoso\nNIM: 312310803", "Pendahuluan & Literatur", "Latar belakang, tujuan, kajian 12 literatur IEEE, penyelarasan slide & Bab I–II.", "docs/scope.md, references.md, decisions.md, BAB I–II"],
            ["Muhammad Dhean Shfawan\nNIM: 312310139", "Dataset Card & Dokumentasi", "Profil PlantVillage (36.320 citra, CC BY-SA 3.0), grafik distribusi, kesimpulan, Bab III & VII.", "docs/dataset_card.md, dataset_distribution.png, paket PDF/ZIP"],
        ],
        header_bg=EMERALD, font_size=9.8, highlight_col=0
    )

    add_rect(s12, Inches(0.70), Inches(4.84), Inches(11.90), Inches(1.22), fill_color=NAVY_MID, border_color=EMERALD_BRIGHT, border_pt=1.0, rounded=True)
    add_textbox_lines(s12, Inches(0.92), Inches(4.94), Inches(11.45), Inches(1.04), [
        {"text": "Pernyataan Transparansi Penggunaan AI Generatif (Kepatuhan Instruksi #16 PDF Dosen):", "font": "Arial", "size": 11.5, "bold": True, "color": GOLD, "space_before": 0},
        {"text": "AI generatif dimanfaatkan sebagai alat bantu perancangan struktur kode, otomasi pipeline Google Colab, pemformatan naskah/diagram, dan pengujian unit. Seluruh anggota memeriksa hasil, mengeksekusi pelatihan nyata di GPU Tesla T4, memverifikasi angka terhadap CSV/JSON aktual, dan siap diuji pemahamannya secara individu.", "font": "Calibri", "size": 10.5, "color": RGBColor(226, 232, 240), "space_before": 4},
    ], valign=MSO_ANCHOR.MIDDLE)

    add_rect(s12, Inches(0.70), Inches(6.28), Inches(11.90), Inches(0.68), fill_color=GOLD, border_color=None, rounded=True)
    add_textbox_lines(s12, Inches(0.70), Inches(6.28), Inches(11.90), Inches(0.68), [{
        "text": "TERIMA KASIH  •  LANJUT KE DEMONSTRASI LANGSUNG (python demo.py) & TANYA JAWAB",
        "font": "Arial", "size": 15.5, "bold": True, "color": NAVY, "align": PP_ALIGN.CENTER
    }], valign=MSO_ANCHOR.MIDDLE)

    add_note(s12, "Menyajikan tabel pembagian kerja kelompok, pernyataan jujur penggunaan AI sesuai aturan TIF701, dan kesiapan melakukan demo prediksi langsung.")

    output_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_pptx))
    print(f"[OK] Cross-viewer clean PPTX saved to {output_pptx}")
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
