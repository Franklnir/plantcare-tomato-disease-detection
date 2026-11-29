# Model Card: PlantCare-AI (Custom CNN & EfficientNetV2B2)

## 1. Ikhtisar Model
Model Card ini mendokumentasikan dua arsitektur yang dibangun dan dibandingkan untuk tugas klasifikasi 10 penyakit daun tomat pada proyek TIF701 Kelompok 1:
1. **Model A — Custom CNN (Baseline):**
   - Arsitektur Convolutional Neural Network 3-blok yang dilatih dari awal (*from scratch*) dengan inisialisasi bobot acak (He normal).
   - Blok 1: Conv2D(32, 3×3) + BatchNorm + ReLU + MaxPool(2×2)
   - Blok 2: Conv2D(64, 3×3) + BatchNorm + ReLU + MaxPool(2×2)
   - Blok 3: Conv2D(128, 3×3) + BatchNorm + ReLU + MaxPool(2×2)
   - Classifier Head: GlobalAveragePooling2D + Dense(128, ReLU) + Dropout(0.3) + Dense(10, Softmax)
   - Normalisasi internal: `Rescaling(1./255.)`

2. **Model B — EfficientNetV2B2 (Transfer Learning):**
   - Arsitektur berbasis blok Fused-MBConv dan MBConv yang dirancang untuk efisiensi parameter dan komputasi (Tan & Le, 2021).
   - Bobot awal: Pretrained ImageNet-1k (Keras Applications).
   - Backbone: `include_preprocessing=True` (menangani normalisasi input rentang [0, 255] secara internal).
   - Head: GlobalAveragePooling2D + Dropout(0.3) + Dense(10, Softmax).
   - Skema Pelatihan Dua Fase:
     - *Phase B1 (Feature Extraction):* Bobot backbone dibekukan (`base.trainable = False`), head dilatih dengan Adam (learning rate 1e-3).
     - *Phase B2 (Fine-Tuning):* Membuka 30 layer teratas backbone dengan menjaga seluruh layer `BatchNormalization` tetap beku (`trainable = False`) dan menggunakan learning rate sangat rendah (1e-5).

## 2. Kontrak Input dan Output
- **Bentuk Input:** `(batch_size, 260, 260, 3)`
- **Tipe Data Input:** `float32` dalam rentang `[0.0, 255.0]` (RGB asli).
- **Format Output:** Distribusi probabilitas Softmax 10 kelas (jumlah total probabilitas = 1.0).

## 3. Protokol Pelatihan & Seleksi
- **Hardware Pelatihan:** GPU NVIDIA Tesla T4 (16 GB VRAM) di lingkungan Google Colab.
- **Ukuran Batch:** 16 (dengan Shuffle buffer 1024 dan Prefetch AUTOTUNE).
- **Fungsi Loss:** `SparseCategoricalCrossentropy(from_logits=False)`.
- **Kriteria Seleksi:** Checkpoint terbaik dipilih murni berdasarkan metrik `val_macro_f1` pada validation set (tie-breaker `val_loss`). Test set tidak pernah digunakan selama pelatihan atau penyesuaian hyperparameter.

## 4. Batasan Teknis dan Keterbatasan
- **Domain Shift:** Akurasi pengujian pada dataset PlantVillage yang berlatar belakang terkontrol tidak menjamin ketahanan terhadap daun di kebun riil dengan bayangan kuat, dedaunan tumpang tindih, atau latar belakang tanah dan gulma.
- **Closed-Set Classification:** Model tidak memiliki kelas OOD (Out-Of-Distribution) atau open-set rejection. Citra non-tomat akan tetap dipetakan ke salah satu dari 10 kelas dengan tingkat keyakinan tertentu.
- **Rekomendasi:** Pengguna harus membaca nilai keyakinan (*confidence*) secara kritis dan tidak mengambil tindakan agronomis radikal tanpa konfirmasi visual dari ahli pertanian.
