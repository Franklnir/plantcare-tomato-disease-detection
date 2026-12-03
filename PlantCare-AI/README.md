# PlantCare-AI: Klasifikasi Penyakit Daun Tanaman Menggunakan CNN

**TIF701 Kecerdasan Buatan (Gasal 2026/2027) — Kelompok 1**  
**Dosen Pengampu:** Donny Maulana, S.Kom., M.M.S.I.  
**Model Release:** EfficientNetV2B2 Transfer Learning (Keras v3)

---

## 1. Panduan Menjalankan Demonstrasi Interaktif

Proyek ini menyediakan antarmuka demonstrasi terpadu berbasis **Terminal CLI sebagai antarmuka utama**, dengan opsi membuka tampilan Web interaktif di browser langsung dari menu CLI.

### Cara Menjalankan:

**Opsi 1: Melalui Command Line / Terminal (Direkomendasikan)**
```bash
python demo.py
```

**Opsi 2: Menggunakan File Batch Windows (Klik Ganda)**
Cukup klik ganda pada berkas:
```text
jalankan_demo.bat
```

---

## 2. Pilihan Menu Demonstrasi di CLI

Saat `python demo.py` dijalankan, Anda akan disajikan menu interaktif:

```text
======================================================================
    PLANTCARE-AI: DEMONSTRASI KLASIFIKASI PENYAKIT DAUN TOMAT
    TIF701 Kecerdasan Buatan (Kelompok 1) — Dosen: Donny Maulana
    Model Release: EfficientNetV2B2 Transfer Learning (Keras v3)
======================================================================
 Pilih Mode Demonstrasi:
  [1] Uji Citra Sampel Asli PlantVillage (Pilih dari daftar daun)
  [2] Uji Citra Daun Kustom / Mandiri (Input file gambar Anda)
  [3] Uji Cepat Seluruh Sampel Demo (Tabel Evaluasi Batch)
  [4] Buka Antarmuka Web Interaktif Lengkap di Browser (Web App)
  [5] Lihat Informasi Model & Integritas Metrik Pengujian
  [0] Keluar dari Program
======================================================================
```

### Penjelasan Setiap Opsi:
1. **[1] Uji Citra Sampel Asli PlantVillage**:
   Menampilkan daftar 10 sampel citra daun tomat autentik dari seluruh 10 kelas (daun sehat, bercak bakteri, hawar awal, hawar akhir, kapang daun, bercak septoria, tungau laba-laba, bercak sasaran, virus kuning keriting, virus mosaik). Model akan melakukan inferensi di terminal, menampilkan Top-3 prediksi probabilitas, latensi inferensi, diagnosis penyakit, gejala, dan rekomendasi agronomi penanganan. Di akhir prediksi CLI, terdapat opsi untuk melihat visualisasi kartu diagnosis di browser jika diinginkan.
2. **[2] Uji Citra Daun Kustom / Mandiri**:
   Memungkinkan pengguna mengetikkan path atau melakukan drag & drop berkas citra daun sembarang (`.jpg` / `.png`) dari komputer untuk langsung didiagnosis oleh model.
3. **[3] Uji Cepat Seluruh Sampel Demo (Batch Table)**:
   Menjalankan inferensi batch terhadap seluruh citra sampel sekaligus dan menampilkan tabel ringkas performa diagnosis, tingkat keyakinan (confidence), serta latensi waktu eksekusi.
4. **[4] Buka Antarmuka Web Interaktif di Browser (Web App)**:
   Menjalankan server web lokal (`demo_app.py`) dan secara otomatis membuka browser di `http://127.0.0.1:8501`. Web app memiliki fitur drag & drop visual, preview gambar, tombol sampel instan, bilah probabilitas berwarna, dan rekomendasi perawatan agronomi.
5. **[5] Lihat Informasi Model & Integritas Metrik Pengujian**:
   Menampilkan ringkasan spesifikasi arsitektur, ukuran file, checksum SHA256, parameter input, serta verifikasi kepatuhan split data anti-kebocoran.

---

## 3. Berkas Luaran Pengumpulan Tugas (Folder `submission/`)

1. **`Kelompok_01_TIF701_Laporan.pdf`** (1,41 MB): Laporan lengkap proyek akhir 20 halaman (14 halaman teks isi utama BAB I–VII, memenuhi ketentuan dosen 10–15 halaman), format IEEE 12 referensi, 12 gambar (diagram alur/arsitektur terpecah besar & grafik hasil), 8 tabel lengkap, serta Daftar Isi/Tabel/Gambar otomatis berhalaman.
2. **`Kelompok_01_TIF701_Laporan.docx`** (6,46 MB): Master naskah laporan format Microsoft Word (identitas anggota terisi lengkap pada sampul & lampiran).
3. **`Kelompok_01_TIF701_Presentasi.pptx`** (6,17 MB): Slide presentasi sidang 12 slide terintegrasi grafik, diagram arsitektur, matriks konfusi, kartu metrik, identitas anggota, dan speaker notes.
4. **`Kelompok_01_TIF701_Kode_Program.zip`** (7,68 MB): Paket kode program lengkap, konfigurasi, test `pytest`, artefak eksperimen, 14 grafik/diagram PNG, skrip demo, dan 10 sampel citra.
5. **`model.keras`** (45.15 MB, SHA256: `270e05ce7e...`): Bobot model release final Keras v3 terlatih GPU Tesla T4.
6. **`manifest.json`**: Daftar inventaris berkas, ukuran, dan checksum SHA256 seluruh deliverable.

---

## 4. Hasil Eksperimen dan Ringkasan Metrik Aktual

Evaluasi dilakukan pada 7.262 citra test set yang dikunci rapat menggunakan protokol Stratified Group Split (Zero data leakage):

| Metrik Evaluasi | Model A: Custom CNN (Baseline) | Model B: EfficientNetV2B2 (Transfer Learning) | Selisih / Evaluasi Ilmiah |
|---|:---:|:---:|---|
| **Test Accuracy** | **36.59%** | **69.43%** | Model B unggul substansial (+32.84%) |
| **Macro Precision** | 8.81% | **73.61%** | Model B unggul substansial (+64.80%) |
| **Macro Recall** | 23.34% | **62.94%** | Model B unggul substansial (+39.60%) |
| **Macro-F1 Score** | 12.69% | **62.58%** | Model B unggul substansial (+49.89%) |
| **Weighted-F1 Score** | 21.45% | **70.16%** | Model B unggul substansial (+48.71%) |
| **Jumlah Parameter** | 111.722 | 8.783.464 | Model A 78x lebih ringan |
| **Ukuran File Bobot** | 1.36 MB | 45.15 MB | Model A 33x lebih kecil |
| **Latensi Batch-1 (GPU T4 Eager)** | 16.02 ms | 415.57 ms | Model A ~26x lebih responsif |
| **Total Kesalahan Prediksi** | 4.605 dari 7.262 | **2.220 dari 7.262** | Model B mereduksi kesalahan hingga 51.8% |
| **Status Seleksi Protokol** | Ditolak (Underfitting) | **TERPILIH RESMI** | Memenuhi seluruh syarat akurasi & generalisasi |
