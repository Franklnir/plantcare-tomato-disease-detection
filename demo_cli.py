"""
PlantCare-AI CLI Quick Demo
Menjalankan inferensi prediksi pada gambar daun atau seluruh sampel demo.
Contoh penggunaan:
  python demo_cli.py demo_samples/hawar_akhir.jpg
  python demo_cli.py --all
"""

import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PLANTCARE_DIR = BASE_DIR / "PlantCare-AI"
if (PLANTCARE_DIR / "src").exists():
    sys.path.insert(0, str(PLANTCARE_DIR / "src"))
elif (BASE_DIR / "src").exists():
    sys.path.insert(0, str(BASE_DIR / "src"))

from plantcare.inference import PlantCarePredictor

BUNDLE_PATHS = [
    PLANTCARE_DIR / "models" / "release",
    BASE_DIR / "submission",
    BASE_DIR / "models" / "release"
]
BUNDLE_PATH = next((p for p in BUNDLE_PATHS if (p / "model.keras").exists()), None)
if not BUNDLE_PATH:
    print("[ERROR] File model.keras tidak ditemukan di direktori submission atau models/release!")
    sys.exit(1)

predictor = PlantCarePredictor(bundle_dir=BUNDLE_PATH)

def test_single_image(img_path):
    p = Path(img_path)
    if not p.exists():
        print(f"[ERROR] Gambar tidak ditemukan: {p}")
        return
    res = predictor.predict_image(p, top_k=3)
    top1 = res["top_k"][0]
    print("\n" + "="*60)
    print(f" HASIL PREDIKSI: {p.name}")
    print("="*60)
    print(f"  Diagnosis Utama : {top1['display_name']} ({top1['label']})")
    print(f"  Tingkat Keyakinan: {top1['confidence']*100:.2f}%")
    print(f"  Latensi Inferensi: {res['inference_ms']:.2f} ms")
    print("\n  Top-3 Probabilitas:")
    for item in res["top_k"]:
        bar = "█" * int(item['confidence'] * 25)
        print(f"   [{item['rank']}] {item['display_name']:35} {item['confidence']*100:5.1f}% | {bar}")
    print("="*60 + "\n")

def test_all_samples():
    sample_dir = BASE_DIR / "demo_samples"
    if not sample_dir.exists():
        sample_dir = PLANTCARE_DIR / "demo_samples"
    
    samples = sorted(list(sample_dir.glob("*.jpg")) + list(sample_dir.glob("*.png")))
    if not samples:
        print("[ERROR] Tidak ada sampel gambar di demo_samples/")
        return

    print("\n" + "="*80)
    print(" MENJALANKAN UJI INFERENSI PADA SELURUH SAMPEL DEMO PLANTVILLAGE")
    print("="*80)
    print(f"{'Nama Berkas':25} | {'Prediksi Diagnosis':30} | {'Keyakinan':10} | {'Latensi':10}")
    print("-"*80)

    for s in samples:
        t0 = time.perf_counter()
        res = predictor.predict_image(s, top_k=1)
        lat = (time.perf_counter() - t0) * 1000.0
        top1 = res["top_k"][0]
        print(f"{s.name:25} | {top1['display_name'][:30]:30} | {top1['confidence']*100:8.1f}% | {lat:7.1f} ms")
    print("="*80 + "\n")

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ["--all", "-a"]:
        test_all_samples()
    else:
        test_single_image(sys.argv[1])
