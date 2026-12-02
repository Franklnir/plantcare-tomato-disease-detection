# Pembagian Peran dan Bukti Kontribusi Anggota Kelompok

**Kelompok 1 | TIF701 Kecerdasan Buatan | Gasal 2026/2027**  
**Dosen Pengampu:** Donny Maulana, S.Kom., M.M.S.I.  

Sesuai ketentuan Bagian D pada Panduan Tugas Proyek TIF701, tabel berikut merinci alokasi peran, tanggung jawab, bagian laporan yang disusun, dan bukti kerja empiris dari masing-masing anggota kelompok.  
*(Catatan Integritas: Nama lengkap dan NIM diisi/dikonfirmasi langsung oleh anggota sebelum diserahkan).*

| No | Nama Lengkap & NIM | Peran Utama | Tanggung Jawab & Bagian Laporan | Bukti Kontribusi Nyata |
|---|---|---|---|---|
| 1 | **Irsyad [Isi Nama Lengkap]**<br>NIM: `[Isi NIM]` | Anggota 1 (Koordinator) | - Perumusan latar belakang, urgensi, rumusan masalah, dan batasan ruang lingkup.<br>- Penulisan Bab I (Pendahuluan) & Bab II (Landasan Teori dan Studi Literatur).<br>- Koordinasi sesi Google Colab & review kepatuhan etika karya ilmiah. | - Dokumen `docs/scope.md` & `docs/decisions.md`.<br>- Pemilihan 12 rujukan IEEE (`docs/references.md`).<br>- Pengawasan pipeline Colab GPU Tesla T4. |
| 2 | **[Isi Nama Anggota 2]**<br>NIM: `[Isi NIM]` | Anggota 2 (Data & Split) | - Akuisisi dataset PlantVillage resmi (revisi `9e97599868962bd0079b8db4b7f1efa9185fa1e7`, lisensi CC BY-SA 3.0).<br>- Ekstraksi `leaf_id` & deduplikasi Connected Components (18.147 grup).<br>- Implementasi StratifiedGroupKFold 0-leakage & Bab III. | - Skrip `src/plantcare/dataset.py`, `split.py`, `preprocess.py`.<br>- Artefak `data/manifests/*.csv` (36.320 citra).<br>- Laporan audit kebocoran data `data/audit/split_audit.json` (0 leakage). |
| 3 | **[Isi Nama Anggota 3]**<br>NIM: `[Isi NIM]` | Anggota 3 (Model & Training) | - Perancangan arsitektur Model A (Custom CNN 111.722 params) & Model B (EfficientNetV2B2 8.783.464 params).<br>- Callback validation Macro-F1 & two-phase fine-tuning (Top-30, BN frozen).<br>- Penulisan Bab IV & Bab V. | - Skrip `src/plantcare/models.py`, `train.py`, `colab_runner.py`.<br>- Log `runs/custom_cnn/history.csv` & `runs/efficientnetv2b2/history_*.csv`.<br>- Penguncian seleksi validasi `results/final/selection.json`. |
| 4 | **[Isi Nama Anggota 4]**<br>NIM: `[Isi NIM]` | Anggota 4 (Evaluasi, QA & Demo) | - Pengujian satu kali pada 7.262 citra test set terkunci.<br>- Perhitungan Accuracy, Macro/Weighted Precision, Recall, F1, Confusion Matrix & Error Analysis.<br>- Uji reload parity model release & demonstrasi CLI/Web, Bab VI & VII. | - Skrip `src/plantcare/evaluate.py`, `export.py`, `inference.py`, `demo.py`, `demo_app.py`.<br>- Artefak `results/final/comparison.csv`, `metrics.json`, grafik PNG.<br>- Release model `submission/model.keras` (45,15 MB, parity 0,0). |
| - | **Seluruh Anggota** | Integrasi & Presentasi | - Penyelarasan laporan PDF (A4, TNR 12 pt, spasi 1,15, margin 2,5 cm) & PPTX 12 slide.<br>- Verifikasi angka laporan vs JSON/CSV & simulasi demo individu. | - `Kelompok_01_TIF701_Laporan.pdf/.docx`, `Presentasi.pptx`, `Kode_Program.zip`. |
