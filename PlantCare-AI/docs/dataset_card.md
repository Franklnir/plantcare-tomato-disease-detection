# Dataset Card: PlantVillage Tomato Leaf Disease

## 1. Identitas dan Metadata Dataset
- **Nama Dataset:** PlantVillage (Tomato Crop Subset, Color Variant)
- **Repositori Resmi:** Hugging Face `mohanty/PlantVillage` / GitHub `spMohanty/PlantVillage-Dataset`
- **Revisi Pinned:** `9e97599868962bd0079b8db4b7f1efa9185fa1e7`
- **Lisensi Data:** Creative Commons Attribution-ShareAlike 3.0 Unported (CC BY-SA 3.0)
- **Publikasi Primer:** Mohanty, S. P., Hughes, D. P., & Salathé, M. (2016). *Using Deep Learning for Image-Based Plant Disease Detection*. Frontiers in Plant Science, 7, 1419. [DOI: 10.3389/fpls.2016.01419](https://doi.org/10.3389/fpls.2016.01419)

## 2. Ruang Lingkup dan Kelas Target
Dataset dibatasi khusus untuk 10 kelas daun tomat (*Solanum lycopersicum*) varian color (RGB asli):
1. `Tomato___Bacterial_spot` (Bercak bakteri / *Xanthomonas*)
2. `Tomato___Early_blight` (Hawar awal / *Alternaria solani*)
3. `Tomato___Late_blight` (Hawar akhir / *Phytophthora infestans*)
4. `Tomato___Leaf_Mold` (Kapang daun / *Passalora fulva*)
5. `Tomato___Septoria_leaf_spot` (Bercak daun Septoria / *Septoria lycopersici*)
6. `Tomato___Spider_mites Two-spotted_spider_mite` (Tungau laba-laba bercak dua / *Tetranychus urticae*)
7. `Tomato___Target_Spot` (Bercak target / *Corynespora casiicola*)
8. `Tomato___Tomato_Yellow_Leaf_Curl_Virus` (Virus keriting daun kuning tomat / TYLCV)
9. `Tomato___Tomato_mosaic_virus` (Virus mosaik tomat / ToMV)
10. `Tomato___healthy` (Daun sehat tanpa patogen)

## 3. Karakteristik Citra dan Kualitas
- **Resolusi Asal:** Mayoritas 256 × 256 piksel RGB.
- **Kondisi Pengambilan:** Latar belakang terkontrol (papan alas homogen berwarna abu-abu/hitam/kertas).
- **Format:** JPEG / 8-bit per saluran warna RGB.

## 4. Analisis Potensi Data Leakage & Solusi
Dalam dataset asli, sejumlah foto merupakan pemotretan berulang dari satu daun fisik yang sama (`leaf_id`) dengan sudut/pencahayaan sedikit berbeda. Jika dilakukan random train/test split biasa, model dapat "menghafal" daun yang sama di data uji sehingga akurasi menjadi semu (*over-optimistic*).
- **Mitigasi:** Diterapkan algoritma *Connected Components* berbasis `leaf_id`, sha256 bytes identik, dan RGB pixel hash identik untuk mengelompokkan sampel ke dalam `group_id`.
- **Protokol Split:** Menggunakan `StratifiedGroupKFold` 5-fold (Train ~64%, Validation ~16%, Test ~20%), dengan jaminan matematis 0 overlap lintas split.

## 5. Batasan dan Bias
- **Controlled Environment Bias:** Latar belakang buatan yang seragam tidak mencerminkan latar belakang kebun riil (tanah, batang, gulma, langit, bayangan dinamis).
- **Closed-Set Assumption:** Model hanya dapat mengenali 10 kelas ini dan akan memaksakan prediksi pada daun non-tomat atau penyakit di luar daftar.
- **Bukan Alat Diagnosis Mandiri:** Hasil inferensi ditujukan untuk edukasi dan skrining awal, bukan rekomendasi penyemprotan bahan kimia pertanian tanpa supervisi pakar.
