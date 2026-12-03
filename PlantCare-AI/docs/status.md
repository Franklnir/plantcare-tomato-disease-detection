# Status Gate Pelaksanaan Proyek PlantCare-AI

Pembaruan terkini: 3 Desember 2026.

| Gate | Deskripsi | Status | Bukti / Catatan |
|---|---|---|---|
| **G0** | Spesifikasi, Scope, ADR & Backlog | **PASS** | `docs/scope.md`, `docs/decisions.md`, `configs/experiment.yaml` diverifikasi lengkap dan konsisten. |
| **G1** | Setup Repositori & Environment Check | **PASS** | `pyproject.toml`, `requirements.txt`, runtime Colab Tesla T4 GPU (16 GB VRAM, TF 2.21.0, CUDA 13.0). |
| **G2** | Dataset Acquisition & EDA Tomato 10 Kelas | **PASS** | 36.320 citra tomat dari PlantVillage resmi (`mohanty/PlantVillage` rev `9e97599`), verifikasi SHA256 & pixel hash. |
| **G3** | Anti-leakage Group Split & Manifests | **PASS** | 18.147 grup daun independen. Train (23.248; 64%), Val (5.810; 16%), Test (7.262; 20%). Group & SHA leakage = 0 (`data/audit/split_audit.json`). |
| **G4** | Training Model A (Custom CNN) & Model B (B2) | **PASS** | Model A berhenti di Epoch 9 (EarlyStopping terbaik Epoch 4, val_macro_f1 0.1266). Model B terlatih 10 epoch head + 20 epoch fine-tuning (best val_macro_f1 0.6250, val_acc 69.43%). Seleksi mengunci Model B. |
| **G5** | Locked Test Evaluation & Error Analysis | **PASS** | Evaluasi 7.262 citra test set: Custom CNN (Akurasi 36.59%, Macro-F1 12.69%, Latensi 16.02 ms); EfficientNetV2B2 (Akurasi 69.43%, Macro-F1 62.58%, Latensi 415.57 ms). Matriks kebingungan dan analisis error tersimpan lengkap. |
| **G6** | Model Export & Parity Reload Verification | **PASS** | Model rilis diekspor ke `models/release/model.keras` (45.15 MB, SHA256: `270e05ce7e...`). Uji reload parity: selisih absolut maksimum 0.0 (PASS). |
| **G7** | Laporan Akademik PDF/DOCX & Slide Presentasi | **PASS** | Laporan akademik DOCX & PDF (`20 halaman total; BAB I–VII tepat 14 halaman isi`, TNR 12 pt, 1.15 spasi, margin 2.5 cm, 12 sitasi IEEE, 12 gambar & diagram alur/arsitektur terpecah jelas, 8 tabel, Daftar Isi/Tabel/Gambar otomatis berhalaman, serta identitas & NIM 4 anggota: Irsyad, Faisal Fajar M, Sena Dwi Ilham Santoso, Muhammad Dhean Shfawan) serta PPTX 12 slide terintegrasi grafik & speaker notes. |
| **G8** | Quality Assurance, Packaging & Final Hand-off | **PASS** | Unit test pytest 7/7 lulus; demo CLI (`demo.py`, `demo_cli.py`, `jalankan_demo.bat`) & Web App (`demo_app.py`) teruji; bundel kode `submission/Kelompok_01_TIF701_Kode_Program.zip` dan checksum SHA256 terverifikasi di `submission/manifest.json`. |

## Rangkuman Metrik Aktual (Data Uji 7.262 Citra)

```
+------------------------------------+-----------------------+-----------------------+---------------------------+
| Metrik Pengujian                   | Model A (Custom CNN)  | Model B (EfficientNet)| Catatan Evaluasi          |
+------------------------------------+-----------------------+-----------------------+---------------------------+
| Test Accuracy                      | 36.59%                | 69.43%                | Model B unggul +32.84%    |
| Macro Precision                    | 8.81%                 | 73.61%                | Model B unggul +64.80%    |
| Macro Recall                       | 23.34%                | 62.94%                | Model B unggul +39.60%    |
| Macro-F1 Score                     | 12.69%                | 62.58%                | Model B unggul +49.89%    |
| Weighted-F1 Score                  | 21.45%                | 70.16%                | Model B unggul +48.71%    |
| Jumlah Parameter                   | 111,722               | 8,783,464             | Model A 78x lebih kecil   |
| Ukuran File Bobot (.keras)         | 1.36 MB               | 45.15 MB              | Model A 33x lebih ringan  |
| Latensi Batch 1 (Median / p95)     | 16.02 / 19.76 ms      | 415.57 / 608.55 ms    | Model A 26x lebih cepat   |
| Waktu Pelatihan (Tesla T4 GPU)     | 1,210.6 detik         | 5,390.7 detik         | Model A 4.4x lebih cepat  |
| Total Kesalahan Prediksi           | 4,605 dari 7,262      | 2,220 dari 7,262      | Model B reduksi error 52% |
| Status Seleksi Protokol            | Ditolak (Baseline)    | TERPILIH SEBAGAI RILIS| Lulus seluruh kriteria    |
+------------------------------------+-----------------------+-----------------------+---------------------------+
```
