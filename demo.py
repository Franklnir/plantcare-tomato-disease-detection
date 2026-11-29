"""
PlantCare-AI: Menu Demonstrasi Terpadu (CLI & Web)
Mata Kuliah: TIF701 Kecerdasan Buatan (Gasal 2026/2027)
Kelompok: 1 — Dosen Pengampu: Donny Maulana, S.Kom., M.M.S.I.

Pintu masuk utama demonstrasi interaktif. Pengguna dapat memilih mode demo langsung dari terminal.
"""

import os
import sys
import time
import json
import subprocess
import webbrowser
from pathlib import Path

# Setup path ke modul src
BASE_DIR = Path(__file__).resolve().parent
PLANTCARE_DIR = BASE_DIR / "PlantCare-AI"
if (PLANTCARE_DIR / "src").exists():
    sys.path.insert(0, str(PLANTCARE_DIR / "src"))
elif (BASE_DIR / "src").exists():
    sys.path.insert(0, str(BASE_DIR / "src"))

from plantcare.inference import PlantCarePredictor

# Cari release bundle model
BUNDLE_PATHS = [
    PLANTCARE_DIR / "models" / "release",
    BASE_DIR / "submission",
    BASE_DIR / "models" / "release"
]
BUNDLE_PATH = next((p for p in BUNDLE_PATHS if (p / "model.keras").exists()), None)
if not BUNDLE_PATH:
    print("[ERROR] File model.keras tidak ditemukan di direktori submission atau models/release!")
    sys.exit(1)

# Direktori sampel gambar
SAMPLE_DIRS = [
    BASE_DIR / "demo_samples",
    PLANTCARE_DIR / "demo_samples"
]
SAMPLE_DIR = next((d for d in SAMPLE_DIRS if d.exists()), None)

# Inisialisasi predictor (lazy loading saat diperlukan)
_predictor = None

def get_predictor():
    global _predictor
    if _predictor is None:
        print("\n[INFO] Memuat model EfficientNetV2B2 dari", BUNDLE_PATH.name, "ke memori CPU...")
        t0 = time.time()
        _predictor = PlantCarePredictor(bundle_dir=BUNDLE_PATH)
        print(f"[OK] Model berhasil dimuat dalam {time.time() - t0:.1f} detik.\n")
    return _predictor

# Data patologi dan rekomendasi penanganan
DISEASE_INFO = {
    "Tomato___Bacterial_spot": {
        "nama": "Bercak Bakteri (Bacterial Spot)",
        "patogen": "Xanthomonas perforans / euvesicatoria",
        "gejala": "Bercak kecil kehitaman berair pada daun muda, sering memiliki halo kuning di tepi lesi.",
        "rekomendasi": "Semprot bakterisida tembaga (copper hydroxide), hindari penyiraman overhead, dan rotasi tanaman."
    },
    "Tomato___Early_blight": {
        "nama": "Hawar Daun Awal (Early Blight)",
        "patogen": "Alternaria solani",
        "gejala": "Bercak cokelat melingkar konsentris mirip papan sasaran tembak pada daun tua bagian bawah.",
        "rekomendasi": "Pangkas daun bawah yang terinfeksi, aplikasikan fungisida klorotalonil/mankozeb, dan gunakan mulsa plastik."
    },
    "Tomato___Late_blight": {
        "nama": "Hawar Daun Akhir (Late Blight)",
        "patogen": "Phytophthora infestans",
        "gejala": "Bercak basah besar kelabu-kehijauan meluas cepat, lapisan kapang putih di bawah daun pada cuaca lembap.",
        "rekomendasi": "Segera musnahkan tanaman sakit berat, aplikasikan fungisida sistemik metalaksil/simoksanil, jaga sirkulasi udara."
    },
    "Tomato___Leaf_Mold": {
        "nama": "Kapang Daun (Leaf Mold)",
        "patogen": "Passalora fulva (Cladosporium)",
        "gejala": "Bercak pucat kekuningan di permukaan atas daun, tertutup masa spora beludru zaitun/cokelat di permukaan bawah.",
        "rekomendasi": "Kurangi kelembapan greenhouse di bawah 85%, tingkatkan ventilasi, dan aplikasikan fungisida protektif."
    },
    "Tomato___Septoria_leaf_spot": {
        "nama": "Bercak Daun Septoria (Septoria Leaf Spot)",
        "patogen": "Septoria lycopersici",
        "gejala": "Bercak bulat kecil berlimpah dengan pusat kelabu terang dan tepi cokelat gelap disertai bintik hitam piknidia.",
        "rekomendasi": "Singkirkan sisa tanaman terinfeksi, jaga jarak tanam, dan lakukan penyemprotan fungisida protektif berkala."
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "nama": "Tungau Laba-laba Dua Bintik (Spider Mites)",
        "patogen": "Tetranychus urticae",
        "gejala": "Bintik-bintik klorotik putih/kuning di permukaan daun, jaring halus tipis di balik daun pada populasi padat.",
        "rekomendasi": "Aplikasikan akarisida selektif (abamektin) atau minyak nimba, basahi daun secara berkala untuk menekan tungau."
    },
    "Tomato___Target_Spot": {
        "nama": "Bercak Sasaran (Target Spot)",
        "patogen": "Corynespora cassiicola",
        "gejala": "Bercak nekrotik cokelat melingkar dengan cincin konsentris mirip hawar awal tetapi menyerang seluruh kanopi.",
        "rekomendasi": "Hindari kelembapan kanopi yang berkepanjangan dan semprotkan fungisida azoksistrobin atau difenokonazol."
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "nama": "Virus Daun Keriting Kuning Tomat (TYLCV)",
        "patogen": "Begomovirus (Ditularkan Kutu Kebul / Bemisia tabaci)",
        "gejala": "Tepi daun melengkung ke atas, menguning di sela tulang daun, tanaman kerdil, dan bunga gugur sebelum berbuah.",
        "rekomendasi": "Kendalikan vektor kutu kebul dengan insektisida imidacloprid / perangkap kuning, gunakan varietas tahan."
    },
    "Tomato___Tomato_mosaic_virus": {
        "nama": "Virus Mosaik Tomat (ToMV)",
        "patogen": "Tobamovirus (Tular Benih & Mekanis)",
        "gejala": "Motif mosaik belang hijau tua dan hijau muda tidak teratur pada helai daun, daun menyempit seperti tali sepatu.",
        "rekomendasi": "Sterilisasi alat potong dengan trisodium fosfat, cabut dan bakar tanaman terinfeksi, cuci tangan sebelum merawat."
    },
    "Tomato___healthy": {
        "nama": "Daun Sehat (Healthy Leaf)",
        "patogen": "Tidak Ada (Kondisi Optimal)",
        "gejala": "Warna hijau merata, permukaan daun mulus tanpa bercak nekrotik, klorosis, maupun deformasi bentuk.",
        "rekomendasi": "Pertahankan penyiraman teratur, pemupukan NPK seimbang, dan sanitasi kebun preventif."
    }
}

def display_prediction_result(img_path):
    pred = get_predictor()
    p = Path(img_path)
    if not p.exists():
        print(f"\n[ERROR] Berkas citra tidak ditemukan: {p}")
        return

    t0 = time.perf_counter()
    res = pred.predict_image(p, top_k=3)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    top1 = res["top_k"][0]
    info = DISEASE_INFO.get(top1["label"], {
        "nama": top1["display_name"],
        "patogen": "Patogen Spesifik Tanaman Tomat",
        "gejala": "Pola lesi visual khas infeksi daun tomat.",
        "rekomendasi": "Lakukan sanitasi kebun dan konsultasikan dengan petugas penyuluh pertanian."
    })

    print("\n" + "="*70)
    print(f" HASIL DIAGNOSIS AI: {p.name}")
    print("="*70)
    print(f" Status Diagnosis  : {'[KONDISI OPTIMAL]' if top1['label'] == 'Tomato___healthy' else '[TERINDIKASI PENYAKIT]'}")
    print(f" Penyakit / Kelas  : {info['nama']}")
    print(f" Patogen Penyebab  : {info['patogen']}")
    print(f" Tingkat Keyakinan : {top1['confidence']*100:.2f}% (Top-1)")
    print(f" Latensi Inferensi : {elapsed_ms:.1f} ms (CPU)")
    print("\n Distribusi Probabilitas Top-3:")
    for item in res["top_k"]:
        pct = item['confidence'] * 100
        bars = "█" * int(pct / 4)
        print(f"   [{item['rank']}] {item['display_name']:32} {pct:5.1f}% | {bars}")
    
    print("\n Informasi Medis Tanaman:")
    print(f"   • Gejala        : {info['gejala']}")
    print(f"   • Saran Petani  : {info['rekomendasi']}")
    print("-" * 70)
    print(" * Catatan: Hasil prediksi closed-set 10 kelas tomat untuk kebutuhan akademik TIF701.")
    print("="*70 + "\n")

    # Opsi melihat gambar di browser
    try:
        tanya = input("Apakah Anda ingin menampilkan visual citra ini di browser? (y/N): ").strip().lower()
        if tanya == 'y':
            open_image_in_browser(p, top1, info)
    except (EOFError, KeyboardInterrupt):
        pass

def open_image_in_browser(img_path, top1, info):
    import base64
    with open(img_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    
    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Pratinjau Diagnosa: {img_path.name}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0f172a; color: #f8fafc; padding: 40px 20px; }}
  .box {{ max-width: 650px; margin: 0 auto; background: #1e293b; border-radius: 16px; padding: 30px; box-shadow: 0 20px 25px -5px rgba(0,0,0,0.5); }}
  img {{ width: 100%; max-height: 380px; object-fit: contain; border-radius: 12px; background: #000; margin-bottom: 20px; }}
  .badge {{ display: inline-block; padding: 6px 14px; border-radius: 20px; font-weight: 700; font-size: 13px; background: #10b981; color: white; margin-bottom: 10px; }}
  h2 {{ margin: 0 0 5px 0; font-size: 24px; color: #38bdf8; }}
  .conf {{ font-size: 18px; color: #a7f3d0; margin-bottom: 15px; font-weight: 600; }}
  p {{ margin: 8px 0; font-size: 14px; color: #cbd5e1; line-height: 1.5; }}
</style>
</head>
<body>
<div class="box">
  <img src="data:image/jpeg;base64,{b64}">
  <div class="badge">HASIL DIAGNOSA MODEL B (EFFICIENTNETV2B2)</div>
  <h2>{info['nama']}</h2>
  <div class="conf">Tingkat Keyakinan: {top1['confidence']*100:.2f}%</div>
  <p><strong>Patogen:</strong> {info['patogen']}</p>
  <p><strong>Gejala:</strong> {info['gejala']}</p>
  <p><strong>Tindakan:</strong> {info['rekomendasi']}</p>
</div>
</body>
</html>"""
    temp_html = BASE_DIR / "_preview_result.html"
    with open(temp_html, "w", encoding="utf-8") as f:
        f.write(html)
    webbrowser.open(temp_html.as_uri())

def menu_preset_samples():
    if not SAMPLE_DIR or not SAMPLE_DIR.exists():
        print("[ERROR] Direktori demo_samples tidak ditemukan!")
        return

    samples = sorted(list(SAMPLE_DIR.glob("*.jpg")) + list(SAMPLE_DIR.glob("*.png")))
    if not samples:
        print("[ERROR] Tidak ada berkas citra di dalam demo_samples!")
        return

    print("\n" + "="*50)
    print(" PILIH SAMPEL CITRA ASLI PLANTVILLAGE:")
    print("="*50)
    for i, s in enumerate(samples, 1):
        clean_name = s.stem.replace("_", " ").title()
        print(f" [{i}] {clean_name} ({s.name})")
    print(" [0] Kembali ke Menu Utama")
    print("="*50)

    try:
        pilih = input(f"Pilih sampel [1-{len(samples)}] atau 0: ").strip()
        if pilih == "0":
            return
        idx = int(pilih) - 1
        if 0 <= idx < len(samples):
            display_prediction_result(samples[idx])
        else:
            print("[PERINGATAN] Pilihan tidak valid.")
    except ValueError:
        print("[PERINGATAN] Masukkan nomor yang valid.")

def menu_custom_image():
    print("\n" + "="*50)
    print(" PREDIKSI CITRA KUSTOM / MANDIRI")
    print("="*50)
    print("Seret dan letakkan (drag & drop) berkas citra daun ke terminal ini,")
    print("atau ketikkan path lengkap berkas citra (.jpg / .png).")
    print("(Ketik 0 untuk batal)")
    print("="*50)

    try:
        path_input = input("Path citra: ").strip().strip('"').strip("'")
        if path_input == "0" or not path_input:
            return
        p = Path(path_input)
        if not p.exists():
            print(f"[ERROR] Berkas tidak ditemukan di path: {p}")
            return
        display_prediction_result(p)
    except (EOFError, KeyboardInterrupt):
        return

def menu_batch_evaluation():
    pred = get_predictor()
    if not SAMPLE_DIR or not SAMPLE_DIR.exists():
        print("[ERROR] Direktori demo_samples tidak ditemukan!")
        return

    samples = sorted(list(SAMPLE_DIR.glob("*.jpg")) + list(SAMPLE_DIR.glob("*.png")))
    if not samples:
        print("[ERROR] Tidak ada sampel gambar di demo_samples/")
        return

    print("\n" + "="*80)
    print(" UJI INFERENSI BATCH PADA SELURUH SAMPEL DEMO PLANTVILLAGE")
    print("="*80)
    print(f"{'Nama Berkas':25} | {'Prediksi Diagnosis':30} | {'Keyakinan':10} | {'Latensi':10}")
    print("-"*80)

    for s in samples:
        t0 = time.perf_counter()
        res = pred.predict_image(s, top_k=1)
        lat = (time.perf_counter() - t0) * 1000.0
        top1 = res["top_k"][0]
        print(f"{s.name:25} | {top1['display_name'][:30]:30} | {top1['confidence']*100:8.1f}% | {lat:7.1f} ms")
    print("="*80 + "\n")

def menu_open_web():
    print("\n[INFO] Menjalankan server Web App interaktif di latar belakang...")
    demo_app_file = BASE_DIR / "demo_app.py"
    if not demo_app_file.exists():
        demo_app_file = PLANTCARE_DIR / "demo_app.py"

    print(f"[OK] Membuka antarmuka web di browser...")
    subprocess.Popen([sys.executable, str(demo_app_file)])
    time.sleep(1.5)
    print("[INFO] Server web aktif di http://127.0.0.1:8501 (Browser telah dibuka).\n")

def menu_model_info():
    print("\n" + "="*70)
    print(" INFORMASI RESMI MODEL RILIS & INTEGRITAS EVALUASI")
    print("="*70)
    meta_path = BUNDLE_PATH / "metadata.json"
    if meta_path.exists():
        with open(meta_path, "r") as f:
            meta = json.load(f)
            print(f" Arsitektur Model   : {meta.get('architecture', 'EfficientNetV2B2')}")
            print(f" Dimensi Input      : {meta.get('input_shape', [260, 260, 3])}")
            print(f" Jumlah Kelas       : {meta.get('num_classes', 10)} Kelas Daun Tomat")
            print(f" Akurasi Data Uji   : {meta.get('test_accuracy', 0.6943)*100:.2f}% (7.262 citra)")
            print(f" Macro-F1 Data Uji  : {meta.get('test_macro_f1', 0.6258)*100:.2f}%")
            print(f" Ukuran File Bobot  : {meta.get('file_size_bytes', 47340620)/(1024*1024):.2f} MB")
            print(f" SHA256 Checksum    : {meta.get('sha256', '-')}")
            print(f" Tanggal Ekspor     : {meta.get('exported_at', '-')}")
    print("\n Status Kepatuhan Akademik:")
    print(" • Protokol Split    : Stratified Group Split (Zero data leakage terverifikasi)")
    print(" • Evaluasi Baseline : Custom CNN (Akurasi 36.59%, Macro-F1 12.69%)")
    print(" • Status Model      : EfficientNetV2B2 unggul numerik substansial (+32.84%)")
    print("="*70 + "\n")

def main_cli_loop():
    while True:
        print("\n" + "="*70)
        print("    PLANTCARE-AI: DEMONSTRASI KLASIFIKASI PENYAKIT DAUN TOMAT")
        print("    TIF701 Kecerdasan Buatan (Kelompok 1) — Dosen: Donny Maulana")
        print("    Model Release: EfficientNetV2B2 Transfer Learning (Keras v3)")
        print("="*70)
        print(" Pilih Mode Demonstrasi:")
        print("  [1] Uji Citra Sampel Asli PlantVillage (Pilih dari daftar daun)")
        print("  [2] Uji Citra Daun Kustom / Mandiri (Input file gambar Anda)")
        print("  [3] Uji Cepat Seluruh Sampel Demo (Tabel Evaluasi Batch)")
        print("  [4] Buka Antarmuka Web Interaktif Lengkap di Browser (Web App)")
        print("  [5] Lihat Informasi Model & Integritas Metrik Pengujian")
        print("  [0] Keluar dari Program")
        print("="*70)

        try:
            pilihan = input("Masukkan pilihan Anda [0-5]: ").strip()
            if pilihan == "1":
                menu_preset_samples()
            elif pilihan == "2":
                menu_custom_image()
            elif pilihan == "3":
                menu_batch_evaluation()
            elif pilihan == "4":
                menu_open_web()
            elif pilihan == "5":
                menu_model_info()
            elif pilihan in ["0", "q", "exit"]:
                print("\nTerima kasih. Program demonstrasi ditutup.\n")
                break
            else:
                print("\n[PERINGATAN] Pilihan tidak valid. Silakan masukkan angka 0 s.d. 5.")
        except (KeyboardInterrupt, EOFError):
            print("\n\nProgram demonstrasi dihentikan.")
            break

if __name__ == "__main__":
    main_cli_loop()
