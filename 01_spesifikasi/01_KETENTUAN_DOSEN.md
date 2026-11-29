# Matriks kepatuhan terhadap PDF TIF701

Sumber: `Project_Kecerdasan_Buatan_TIF701.pdf`, 6 halaman. Mata kuliah Kecerdasan Buatan, dosen Donny Maulana, S.Kom., M.M.S.I. Bentuk tugas: perancangan, implementasi, pengujian, presentasi. Deadline, jumlah anggota aktual, durasi presentasi ditetapkan dosen; tidak ditentukan dalam dokumen.

## Traceability matrix

| ID | Ketentuan PDF | Implementasi yang dituntut agent | Bukti / gate |
|---|---|---|---|
| R01 | Hal. 1–2: satu judul per kelompok, persetujuan dosen jika disesuaikan | Kelompok 1 CNN penyakit daun, pembatasan tomat dicatat | `docs/scope.md`, G0 |
| R02 | Hal. 1: model runnable Python/framework setara | CLI, notebook, TensorFlow/Keras | G1, G4, G6 |
| R03 | Hal. 1: dataset sumber/lisensi/jumlah/kelas/cara memperoleh | PlantVillage RGB, dataset card, revision, manifest | G2 |
| R04 | Hal. 1: training-validation-testing, hindari leakage | split berdasarkan leaf_id dan duplikat | G3 |
| R05 | Hal. 1–2: minimal satu NN; baseline jika memungkinkan; kelompok 1 CNN sederhana vs transfer learning jika memungkinkan | Custom CNN + B2 | G4 |
| R06 | Hal. 1–2: accuracy, precision, recall, F1, confusion matrix | metrik testing dua model + per kelas | G5 |
| R07 | Hal. 2: arsitektur, layer, aktivasi, loss, optimizer, hyperparameter, epoch, hardware | model summary, config, environment log | G4 |
| R08 | Hal. 2: laporan 10–15 halaman isi; A4, TNR 12, 1,15, margin 2,5 cm | PDF akademik, pagination audit | G7 |
| R09 | Hal. 2: diagram alur sistem dan/atau arsitektur disusun sendiri | diagram pipeline dan dua model | G7 |
| R10 | Hal. 2–4: nama, NIM, peran, bagian laporan, bukti kontribusi | tabel anggota aktual, bukti review/commit | G7 |
| R11 | Hal. 2: minimal 8 rujukan relevan | verifikasi DOI/URL dan sitasi | G7 |
| R12 | Hal. 2: kode, konfigurasi, petunjuk dapat diakses dosen, tanpa kredensial/data pribadi | README, lockfile, ZIP/repo | G8 |
| R13 | Hal. 2: PDF, kode ZIP atau tautan sesuai dosen | paket pengumpulan | G8 |
| R14 | Hal. 2,5: AI bantu dengan verifikasi dan atribusi | log bantuan AI dan review manusia | G7 |
| R15 | Hal. 3: 8 bagian laporan | template bagian C | G7 |
| R16 | Hal. 4: model/checkpoint jika ukuran dan lisensi memungkinkan | `.keras` + hash + metadata atau tautan sah | G6 |
| R17 | Hal. 4–6: kurva, evaluasi, analisis kesalahan, inferensi | hasil aktual, demo langsung/rekaman | G5–G7 |
| R18 | Hal. 5: larangan manipulasi, tuning test, pelanggaran privasi/lisensi | protokol frozen, audit log | G3–G8 |
| R19 | Hal. 4–5: pemahaman individu dan presentasi | rehearsal, Q&A anggota | G7 |
| R20 | Hal. 6: hasil rendah tetap laporkan apa adanya | analisis keterbatasan, tanpa target palsu | G5–G8 |

## Bobot nilai resmi

| Komponen | Bobot |
|---|---:|
| Identifikasi masalah, tujuan, literatur | 10% |
| Dataset, preprocessing, metodologi | 15% |
| Arsitektur dan pemilihan model | 15% |
| Implementasi dan keberhasilan menjalankan | 20% |
| Evaluasi, analisis, interpretasi | 20% |
| Laporan, kode, dokumentasi, reproducibility | 10% |
| Presentasi, demo, pemahaman individu | 10% |

## Yang tidak diwajibkan
Website, aplikasi Android, IoT, Streamlit, deployment cloud, akurasi minimum, jumlah epoch tertentu, rasio split tertentu, Google Colab, PPT sebagai format pengumpulan terpisah, Grad-CAM, maupun penggunaan B2 adalah pilihan desain (presentasi sendiri wajib). Jangan mengklaim hal tersebut sebagai perintah dosen. Presentasi PPTX disiapkan sebagai media praktis; konfirmasi apakah file PPTX harus diserahkan. Judul resmi tetap dipertahankan jika belum ada persetujuan penyesuaian.
