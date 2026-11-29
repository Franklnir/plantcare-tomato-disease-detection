# Scope, tujuan dan keputusan model

## Masalah dan target
Klasifikasikan satu citra daun tomat menjadi salah satu dari 10 label PlantVillage. Pengguna demonstrasi: mahasiswa/dosen; potensi penggunaan edukasi petani sebagai pengenalan awal, bukan diagnosis definitif. Tidak menangani lokalisasi bercak, multi-daun, hama tak dikenal, tingkat keparahan, rekomendasi pestisida, atau tanaman selain tomat.

Judul resmi: Klasifikasi Penyakit Daun Tanaman Menggunakan Convolutional Neural Network (CNN). Usulan judul jika disetujui: Analisis Perbandingan Custom CNN dan EfficientNetV2B2 dalam Klasifikasi Penyakit Daun Tanaman Tomat.

Pertanyaan eksperimen: (1) bagaimana membangun CNN untuk 10 kelas? (2) bagaimana perbandingan macro-F1, accuracy dan biaya komputasi antara baseline dan B2 transfer learning? (3) kesalahan dan batas generalisasi apa yang ditemukan?

## Mengapa EfficientNetV2B2

| Arsitektur referensi Keras | Parameter | Ukuran | Top-1 ImageNet |
|---|---:|---:|---:|
| EfficientNetV2B0 | 7,2 M | 29 MB | 78,7% |
| EfficientNetV2B2 | 10,2 M | 42 MB | 80,5% |
| EfficientNetV2B3 | 14,5 M | 59 MB | 82,0% |
| ResNet50 | 25,6 M | 98 MB | 74,9% |

B2 dipilih pengguna: kapasitas lebih tinggi daripada B0, masih jauh lebih kecil daripada arsitektur besar, dukungan pretrained ImageNet tersedia langsung dalam Keras. Keluarga EfficientNetV2 memakai blok Fused-MBConv dan MBConv untuk efisiensi. Paper Tan & Le 2021 membahas efisiensi parameter dan training; benchmark lintas dataset penyakit daun 2025 memberi alasan tambahan bahwa keluarga EfficientNetV2 kompetitif. Ini bukan bukti B2 selalu terbaik atau selalu lebih cepat pada hardware tertentu. Ukuran 42 MB referensi mencakup model standar; `include_top=False` dan head 10 kelas mengubah parameter, optimizer/checkpoint dapat menambah ukuran. Laporkan ukuran file aktual dan jumlah parameter `model.count_params()`.

## Hipotesis yang diuji
Transfer learning B2 mungkin memberikan macro-F1 lebih baik daripada CNN sederhana; biaya training/inferensi dapat berbeda. Tidak menjanjikan akurasi 95/99%. Perbandingan menguji dua pendekatan lengkap (arsitektur plus pretraining), bukan efek arsitektur secara terisolasi. Bila kuota cukup, ulang 3 seed atau tambah B2 random initialization sebagai eksperimen opsional, bukan syarat inti. B2 frozen dan fine-tuned dipilih dari validation, bukan test.

## Keputusan implementasi
Gunakan input RGB 260×260 untuk kedua model (resolusi lazim B2); batasi batch awal 16, fallback 8/4 bila OOM. Python + TensorFlow/Keras; CLI sebagai demo utama. Streamlit opsional setelah gate inti. Tidak perlu FastAPI, database, LLM atau API berbayar. Pilihan split final mengikuti test resmi ~20% agar komparabilitas dan integritas sumber terjaga; berbeda dari usulan 70:15:15 sebelumnya, yang bukan ketentuan dosen. Validation ~20% dari train resmi (total sekitar 64:16:20). Rasio aktual dicatat.
