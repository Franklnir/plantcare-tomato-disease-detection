# 🍅 PlantCare-AI: Tomato Leaf Disease Classification using CNN & Transfer Learning

[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.16%2B-FF6F00?logo=tensorflow&logoColor=white)](https://tensorflow.org/)
[![Keras](https://img.shields.io/badge/Keras-v3-D00000?logo=keras&logoColor=white)](https://keras.io/)
[![Google Colab](https://img.shields.io/badge/Google_Colab-Tesla_T4_GPU-F9AB00?logo=googlecolab&logoColor=white)](https://colab.research.google.com/)
[![License: CC BY-SA 3.0](https://img.shields.io/badge/License-CC_BY--SA_3.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/3.0/)
[![Test Accuracy](https://img.shields.io/badge/Test_Accuracy-69.43%25-success)](#-hasil-evaluasi-aktual-7262-citra-test-set)
[![Data Leakage](https://img.shields.io/badge/Data_Leakage-0.00%25_(Group_Split)-blueviolet)](#-protokol-anti-data-leakage)

> **Proyek Akhir Mata Kuliah TIF701 Kecerdasan Buatan (Gasal 2026/2027)**  
> **Kelompok 1** | **Dosen Pengampu:** Donny Maulana, S.Kom., M.M.S.I.  
> Implementasi end-to-end klasifikasi penyakit daun tomat berbasis Convolutional Neural Network (CNN) dari nol (*from scratch*) versus *Transfer Learning* EfficientNetV2B2 pada dataset resmi PlantVillage (36.320 citra) dengan jaminan ilmiah **bebas kebocoran data (*zero data leakage*)**.

---

## 🌟 Sorotan Utama Proyek (Key Highlights)

- 🔬 **Dua Model Dibandingkan Secara Nyata:**
  - **Model A (Baseline):** Custom CNN 3-blok konvolusi dilatih dari nol (*random initialization*), 111.722 parameter.
  - **Model B (Model Utama Terpilih):** EfficientNetV2B2 Transfer Learning dari ImageNet-1k + Fine-Tuning pada 30 layer teratas, 8.783.464 parameter (ukuran file rilis: 45,15 MB).
- 🛡️ **Bebas Kebocoran Data (Zero Leakage Group Split):** Memisahkan 36.320 citra berdasarkan 18.147 spesimen tanaman independen (Train: 23.248, Val: 5.810, Test: 7.262). Tidak ada daun dari tanaman yang sama yang bocor antara data latih dan data uji.
- ⚡ **Antarmuka Demonstrasi Terpadu (CLI & Web):** Menu interaktif di terminal dengan opsi uji sampel instan, uji gambar kustom, tabel batch, dan peluncur Web App lokal di browser.
- 📦 **Artefak Siap Pakai:** Menyertakan bobot model rilis terlatih (`model.keras`), naskah laporan akademik lengkap (PDF & Word), dan slide presentasi sidang (PPTX).

---

## 🚀 Panduan Memulai Cepat (Quick Start)

### 1. Kloning Repositori & Instalasi Dependensi
```bash
# Kloning repositori ini
git clone https://github.com/Franklnir/plantcare-tomato-disease-detection.git
cd plantcare-tomato-disease-detection

# Buat virtual environment (opsional namun disarankan)
python -m venv .venv
# Di Windows:
.venv\Scripts\activate
# Di Linux/macOS:
source .venv/bin/activate

# Instal dependensi
pip install -r PlantCare-AI/requirements.txt
```

### 2. Jalankan Demonstrasi AI

**Opsi A — Melalui Terminal CLI (Utama & Direkomendasikan):**
```bash
python demo.py
```
*(Pengguna Windows juga dapat langsung melakukan **klik ganda** pada file `jalankan_demo.bat`)*

**Opsi B — Langsung ke Web App di Browser:**
```bash
python demo_app.py
```
Buka peramban Anda di `http://127.0.0.1:8501`.

---

## 🖥️ Antarmuka Demonstrasi Interaktif

Saat `python demo.py` dijalankan, terminal akan menyajikan menu terpadu:

```text
======================================================================
    PLANTCARE-AI: DEMONSTRASI KLASIFIKASI PENYAKIT DAUN TOMAT
    TIF701 Kecerdasan Buatan (Kelompok 1) — Dosen: Donny Maulana
    Model Release: EfficientNetV2B2 Transfer Learning (Keras v3)
======================================================================
 Pilih Mode Demonstrasi:
  [1] Uji Citra Sampel Asli PlantVillage (Pilih dari 10 jenis daun)
  [2] Uji Citra Daun Kustom / Mandiri (Input file gambar Anda)
  [3] Uji Cepat Seluruh Sampel Demo (Tabel Evaluasi Batch)
  [4] Buka Antarmuka Web Interaktif Lengkap di Browser (Web App)
  [5] Lihat Informasi Model & Integritas Metrik Pengujian
  [0] Keluar dari Program
======================================================================
```

### Contoh Hasil Diagnosis di Terminal:
```text
======================================================================
 HASIL DIAGNOSIS AI: hawar_akhir.jpg
======================================================================
 Status Diagnosis  : [TERINDIKASI PENYAKIT]
 Penyakit / Kelas  : Hawar Daun Akhir (Late Blight)
 Patogen Penyebab  : Phytophthora infestans
 Tingkat Keyakinan : 98.74% (Top-1)
 Latensi Inferensi : 740.2 ms (CPU)

 Distribusi Probabilitas Top-3:
   [1] Hawar Daun Akhir                  98.7% | ████████████████████████
   [2] Bercak Sasaran                     1.1% | 
   [3] Tungau Laba-laba Dua Bintik        0.1% | 

 Informasi Medis Tanaman:
   • Gejala        : Bercak basah besar kelabu-kehijauan meluas cepat, 
                     lapisan kapang putih di bawah daun pada cuaca lembap.
   • Saran Petani  : Segera musnahkan tanaman sakit berat, aplikasikan 
                     fungisida sistemik metalaksil/simoksanil, jaga 
                     sirkulasi udara.
======================================================================
```

---

## 📊 Hasil Evaluasi Aktual (7.262 Citra Test Set)

Semua metrik dievaluasi pada GPU Tesla T4 Google Colab secara transparan tanpa manipulasi:

| Metrik Evaluasi | Model A: Custom CNN (Baseline) | Model B: EfficientNetV2B2 (Transfer Learning) | Marjin Keunggulan / Analisis |
|---|:---:|:---:|---|
| **Test Accuracy** | **36.59%** | **69.43%** | Model B unggul **+32.84%** |
| **Macro Precision** | 8.81% | **73.61%** | Model B unggul **+64.80%** |
| **Macro Recall** | 23.34% | **62.94%** | Model B unggul **+39.60%** |
| **Macro-F1 Score** | 12.69% | **62.58%** | Model B unggul **+49.89%** |
| **Weighted-F1 Score** | 21.45% | **70.16%** | Model B unggul **+48.71%** |
| **Jumlah Parameter** | 111.722 | 8.783.464 | Model A 78× lebih kecil |
| **Ukuran File Bobot** | 1.36 MB | 45.15 MB | Model A 33× lebih hemat memori |
| **Latensi Inferensi (CPU)** | 16.02 ms | 415.57 ms | Model A 26× lebih responsif |
| **Waktu Training (GPU T4)** | 20 menit 11 detik | 1 jam 29 menit 51 detik | Custom CNN berhenti di epoch 8 (EarlyStopping) |
| **Total Error Data Uji** | 4.605 dari 7.262 | **2.220 dari 7.262** | Model B memangkas kesalahan prediksi sebesar 52% |
| **Keputusan Seleksi** | Ditolak (Underfitting) | **TERPILIH RESMI** | Memenuhi seluruh syarat akurasi & generalisasi |

> **Analisis Ilmiah:** Custom CNN from scratch mengalami *collapse* pada variasi morfologi daun di alam bebas karena tidak memiliki filter spasial hierarkis yang matang. Sebaliknya, EfficientNetV2B2 mampu mengabstraksi lesi halus berkat bobot awal ImageNet dan fine-tuning 30 layer teratas.

---

## 🛡️ Protokol Anti-Data Leakage

Dataset PlantVillage asli memuat pemotretan berulang dari helai daun yang sama. Pembagian acak (*random split*) konvensional menyebabkan bias kebocoran data di mana model menghafal latar belakang daun (menghasilkan akurasi palsu 99%).

Proyek ini menerapkan **Stratified Group Split** berbasis `leaf_id`, checksum SHA256, dan perceptual pixel hash:
```
Total Citra Tomat: 36.320  ===>  18.147 Grup Daun Independen
├── Training Set    : 23.248 citra (64.01%)
├── Validation Set  :  5.810 citra (16.00%)
└── Locked Test Set :  7.262 citra (19.99%)
Audit Leakage: group_leakage = 0, sha_leakage = 0, pixel_leakage = 0 (PASS)
```

---

## 🌿 10 Kelas Penyakit Daun Tomat yang Didukung

| No | Nama Penyakit | Patogen Penyebab | Tanda Gejala Visual | Sampel Demo |
|:---:|---|---|---|:---:|
| 1 | **Daun Sehat** (*Healthy*) | Tidak Ada | Daun hijau merata, mulus tanpa bercak nekrotik | `daun_sehat.jpg` |
| 2 | **Bercak Bakteri** (*Bacterial Spot*) | *Xanthomonas spp.* | Bercak cokelat-hitam kecil berair dengan halo kuning | `bercak_bakteri.jpg` |
| 3 | **Hawar Daun Awal** (*Early Blight*) | *Alternaria solani* | Bercak melingkar konsentris mirip cincin target bidik | `hawar_awal.jpg` |
| 4 | **Hawar Daun Akhir** (*Late Blight*) | *Phytophthora infestans* | Lesi basah kelabu-hijau cepat meluas, kapang putih | `hawar_akhir.jpg` |
| 5 | **Kapang Daun** (*Leaf Mold*) | *Passalora fulva* | Bercak klorotik kuning atas, beludru zaitun di bawah | `kapang_daun.jpg` |
| 6 | **Bercak Septoria** (*Septoria Spot*) | *Septoria lycopersici* | Bercak sirkular kelabu dengan titik hitam piknidia | `bercak_septoria.jpg` |
| 7 | **Tungau Laba-laba** (*Spider Mites*) | *Tetranychus urticae* | Bintik stippling kuning/putih dan jaring halus di balik daun | `tungau_laba_laba.jpg` |
| 8 | **Bercak Sasaran** (*Target Spot*) | *Corynespora cassiicola* | Lesi nekrotik cokelat gelap dengan batas tegas | `bercak_sasaran.jpg` |
| 9 | **Virus Daun Keriting Kuning** (*TYLCV*) | *Begomovirus* (vektor kutu kebul) | Tepi daun menggulung ke atas, kerdil, klorosis interveinal | `virus_kuning_keriting.jpg` |
| 10 | **Virus Mosaik Tomat** (*ToMV*) | *Tobamovirus* | Belang hijau muda-tua acak, daun menyempit mirip tali | `virus_mosaik.jpg` |

---

## 📁 Struktur Repositori

```text
plantcare-tomato-disease-detection/
├── demo.py                          # Skrip utama antarmuka CLI interaktif
├── demo_app.py                      # Server Web App mandiri (Browser UI)
├── demo_cli.py                      # Skrip inferensi cepat via terminal
├── jalankan_demo.bat                # Shortcut peluncur otomatis di Windows
├── demo_samples/                    # 10 citra sampel asli untuk pengujian instan
│   ├── daun_sehat.jpg
│   ├── hawar_akhir.jpg
│   └── ... (10 kelas lengkap)
├── submission/                      # Berkas luaran tugas akhir lengkap
│   ├── Kelompok_01_TIF701_Laporan.pdf      # Laporan akademik (20 hlm, 14 hlm naskah)
│   ├── Kelompok_01_TIF701_Laporan.docx     # Master naskah Microsoft Word
│   ├── Kelompok_01_TIF701_Presentasi.pptx  # Slide presentasi sidang 12 slide
│   ├── Kelompok_01_TIF701_Kode_Program.zip # Paket kode reproducible mandiri
│   ├── model.keras                         # Bobot model terlatih Keras v3 (45,15 MB)
│   └── manifest.json                       # Checksum SHA256 seluruh berkas
├── PlantCare-AI/                    # Modul implementasi inti
│   ├── src/plantcare/               # Paket modular Python (audit, train, evaluate, dsb)
│   ├── configs/                     # experiment.yaml & class_names.json
│   ├── data/audit/ & manifests/     # Manifest CSV train/val/test dan hasil audit split
│   ├── models/release/              # Metadata & model rilis resmi
│   └── results/final/               # CSV prediksi 7.262 citra & 14 diagram/grafik PNG publikasi
└── README.md                        # Dokumentasi komprehensif ini
```

---

## 👥 Anggota Kelompok & Pembagian Tugas

**Mata Kuliah:** TIF701 Kecerdasan Buatan (Gasal 2026/2027)  
**Kelompok:** 1  
**Dosen Pengampu:** Donny Maulana, S.Kom., M.M.S.I.  

* **Irsyad — NIM `312310512` (Koordinator & Model Training Lead):** Perancangan arsitektur Custom CNN & EfficientNetV2B2, skrip split anti-leakage, pipeline training GPU Tesla T4, two-phase fine-tuning, penguncian `val_macro_f1`, dan Bab IV–V.
* **Faisal Fajar M — NIM `312310123` (Evaluasi Metrik & Demo Lead):** Evaluasi data uji 7.262 citra, matriks konfusi, analisis kesalahan, uji reload parity model rilis, antarmuka demo CLI/Web, dan Bab VI.
* **Sena Dwi Ilham Santoso — NIM `312310803` (Pendahuluan & Studi Literatur):** Perumusan masalah, urgensi, kajian 12 literatur ilmiah IEEE, penulisan Bab I–II, dan penyelarasan presentasi.
* **Muhammad Dhean Shfawan — NIM `312310139` (Dokumentasi Dataset & Pengemasan):** Pendataan dataset PlantVillage (36.320 citra, CC BY-SA 3.0), grafik distribusi & pra-pemrosesan, penulisan Bab III & VII (Kesimpulan/Keterbatasan), serta pengemasan berkas akhir.

---

## 📚 Sitasi Ilmiah (References)

1. Mohanty, S. P., Hughes, D. P., & Salathé, M. (2016). *Using Deep Learning for Image-Based Plant Disease Detection*. Frontiers in Plant Science, 7, 1419. [DOI: 10.3389/fpls.2016.01419](https://doi.org/10.3389/fpls.2016.01419).
2. Tan, M., & Le, Q. (2021). *EfficientNetV2: Smaller Models and Faster Training*. International Conference on Machine Learning (ICML 2021), PMLR 139:10096-10106.
3. Hughes, D., & Salathé, M. (2015). *An open access repository of images on plant health to enable the development of mobile disease diagnostics*. arXiv:1511.08060.

---

## 📄 Lisensi

Dataset dilisensikan di bawah [Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0)](https://creativecommons.org/licenses/by-sa/3.0/). Kode program dirilis di bawah lisensi terbuka [MIT License](LICENSE).
