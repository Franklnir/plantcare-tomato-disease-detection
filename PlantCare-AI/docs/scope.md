# Scope dan Ruang Lingkup Proyek PlantCare-AI

## Identitas Proyek
- **Mata Kuliah:** TIF701 Kecerdasan Buatan (Gasal 2026/2027)
- **Kelompok:** 1
- **Dosen Pengampu:** Donny Maulana, S.Kom., M.M.S.I.
- **Judul Resmi (Ketentuan PDF):** Klasifikasi Penyakit Daun Tanaman Menggunakan Convolutional Neural Network (CNN)
- **Usulan Penyesuaian Ruang Lingkup:** Analisis Perbandingan Custom CNN from Scratch dan Transfer Learning EfficientNetV2B2 dalam Klasifikasi 10 Penyakit Daun Tanaman Tomat pada Dataset PlantVillage

## Batasan Masalah (Boundary)
1. **Domain Tanaman:** Khusus daun tanaman tomat (*Solanum lycopersicum*). Tidak mencakup tanaman apel, jagung, anggur, kentang, atau komoditas lain.
2. **Kelas Target:** 10 kelas penyakit/kondisi daun tomat dari dataset resmi PlantVillage varian RGB/color:
   - 0: `Tomato___Bacterial_spot` (Bercak bakteri)
   - 1: `Tomato___Early_blight` (Hawar awal)
   - 2: `Tomato___Late_blight` (Hawar akhir)
   - 3: `Tomato___Leaf_Mold` (Kapang daun)
   - 4: `Tomato___Septoria_leaf_spot` (Bercak Septoria)
   - 5: `Tomato___Spider_mites Two-spotted_spider_mite` (Tungau laba-laba)
   - 6: `Tomato___Target_Spot` (Bercak target)
   - 7: `Tomato___Tomato_Yellow_Leaf_Curl_Virus` (Virus keriting daun kuning)
   - 8: `Tomato___Tomato_mosaic_virus` (Virus mosaik)
   - 9: `Tomato___healthy` (Sehat)
3. **Format Citra Input:** 1 citra tunggal daun tomat, format JPG/PNG, di-resize ke resolusi standar 260 × 260 piksel, 3 saluran warna (RGB), nilai piksel float32 dalam rentang [0, 255].
4. **Karakter Prediksi:** Closed-set classification (probabilitas Softmax dari 10 kelas yang dinormalisasi dengan jumlah mendekati 1).
5. **Non-Scope:**
   - Tidak mencakup lokalisasi bounding box atau segmentasi bercak daun (bukan deteksi objek YOLO/Mask R-CNN).
   - Tidak mencakup rekomendasi dosis pestisida atau diagnosis medis definitif.
   - Tidak menggunakan arsitektur LLM atau model cloud berbayar.
