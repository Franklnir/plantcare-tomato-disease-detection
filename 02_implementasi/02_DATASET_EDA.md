# Dataset PlantVillage dan audit data

Sumber utama: https://huggingface.co/datasets/mohanty/PlantVillage dan https://github.com/spMohanty/PlantVillage-Dataset. Dataset card HF mencantumkan CC BY-SA 3.0, periksa ulang lisensi pada revisi yang digunakan; bedakan lisensi kode loader dan citra. Paper asli: DOI 10.3389/fpls.2016.01419. Dataset keseluruhan sekitar 54.306 citra, 14 spesies dan 26 penyakit. Gunakan varian color saja (hindari gabungan grayscale/segmented karena dapat merupakan daun/citra yang sama).

## Kelas target (urutan kontrak)

| ID | Label folder sumber | Tampilan ID |
|---:|---|---|
| 0 | Tomato___Bacterial_spot | Bercak bakteri |
| 1 | Tomato___Early_blight | Hawar awal |
| 2 | Tomato___Late_blight | Hawar akhir |
| 3 | Tomato___Leaf_Mold | Kapang daun |
| 4 | Tomato___Septoria_leaf_spot | Bercak Septoria |
| 5 | Tomato___Spider_mites Two-spotted_spider_mite | Tungau laba-laba |
| 6 | Tomato___Target_Spot | Bercak target |
| 7 | Tomato___Tomato_Yellow_Leaf_Curl_Virus | Virus keriting daun kuning |
| 8 | Tomato___Tomato_mosaic_virus | Virus mosaik |
| 9 | Tomato___healthy | Sehat |

Nama label harus dicocokkan dengan metadata sumber aktual, termasuk spasi/kapitalisasi. Buat mapping eksplisit jika ada alias, jangan mengandalkan urutan folder atau ID numerik HF. Target sekitar 18.160 gambar tomat; jumlah final wajib dihitung dari revision, setelah audit dan dedup. Tidak perlu mengarang jumlah tiap kelas.

## Akuisisi yang dapat direproduksi
- Rekam URL, revision commit/sha, tanggal akses, config, lisensi dan cara ekstraksi; pin revision dalam config.
- Coba loader terdokumentasi `load_dataset('mohanty/PlantVillage','color', revision=REVISION)`. Inspeksi `features`, split dan sampel; jangan berasumsi Data Studio (preview file path) sama dengan schema loader. Konversi ClassLabel ke nama lewat metadata jika integer.
- Jika versi `datasets` menolak script loader atau hasil hanya kolom text, gunakan repositori resmi (pinned commit) dengan raw/color, file split dan `leaf_grouping`/leaf-map. Periksa schema map sebelum parsing; jangan mengambil sembarang versi library lama tanpa alasan. Boleh gunakan `huggingface_hub` untuk snapshot file relevan dengan filter yang benar dan verifikasi mapping; tidak mengeksekusi script pihak ketiga yang belum diperiksa.
- Filter label tomat; pertahankan `leaf_id` dan official split. Simpan file gambar asli atau salinan lossless yang tercatat, manifest berisi path relatif dan SHA256. Pastikan path berada di bawah data root.
- Jika `leaf_id` hilang, cari metadata resmi dan cocokkan nama berkas. Jangan menyamakan leaf_id dengan filename tanpa bukti. Jika metadata tidak lengkap, karantina dan laporkan; jika tak bisa memastikan integritas, BLOCKED untuk eksperimen final.

## EDA wajib
1. Inventaris jumlah gambar, jumlah grup daun, kelas, ukuran piksel, mode RGB, file corrupt, duplicate hash.
2. Periksa label konflik pada gambar identik: karantina dan laporkan, tidak relabel tanpa dasar.
3. Deteksi duplicate exact (SHA256 bytes dan hash piksel RGB) serta kandidat near-duplicate (pHash opsional, review kandidat; jangan hapus hanya karena daun tampak mirip).
4. Catat setiap exclusion dengan alasan; jangan membuang sampel sulit untuk menaikkan skor. Periksa sampel visual tiap kelas sebelum penguncian test tanpa memakai test untuk memilih preprocessing.
5. Buat grafik jumlah data per kelas, distribusi ukuran, contoh tiap kelas, ringkasan imbalance. Gunakan data train untuk keputusan augmentasi/weight.

## Output G2
`data/manifests/all.csv`, `data/audit/eda_summary.json`, `class_counts.csv`, `exclusions.csv`, `duplicates.csv`, `dataset_revision.json`, contoh citra dan diagram distribusi, `docs/dataset_card.md`. Dataset card berisi sumber, lisensi, tujuan, metode label asal (jika tidak terdokumentasi tulis tidak diketahui), jumlah awal/akhir, kualitas, keterbatasan latar terkontrol, bias, hak redistribusi.
