# Log Eksekusi Perintah (Commands Log)

Dokumentasi perintah aktual yang dijalankan selama proyek:

```bash
# 1. Inspeksi Environment Lokal & GPU Colab
python --version
# Output: Python 3.11.16 lokal (tanpa GPU diskrit)
# Colab Runtime: Python 3.13.16, Tesla T4 16GB VRAM, CUDA 13.0, TF 2.21.0

# 2. Persiapan Struktur & Validasi Kode
python -m plantcare.cli env --config configs/experiment.yaml

# 3. Pipeline Colab GPU (Eksekusi Otomatis & Terverifikasi)
# - Akuisisi Dataset PlantVillage 10 kelas tomat
# - EDA & Deduplikasi Connected Components
# - Stratified Group Split (64:16:20) & Audit 0 Leakage
# - Training Model A (Custom CNN) 30 Epochs
# - Training Model B1 (B2 Frozen Head) 10 Epochs
# - Training Model B2 (B2 Fine-tuning Top 30 Layers) 20 Epochs
# - Seleksi Checkpoint Validasi (val_macro_f1)
# - Evaluasi Locked Test Set & Profiling Latency
# - Export Release Bundle & Verifikasi Parity Reload
```
