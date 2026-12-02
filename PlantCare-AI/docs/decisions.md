# Log Keputusan Teknis (Architectural Decision Records)

## ADR-001: Pemilihan Model Utama EfficientNetV2B2
- **Tanggal:** 28 November 2026
- **Status:** Diterima (Mengikat sesuai keputusan kelompok dan instruksi pengguna)
- **Konteks:** Diperlukan model transfer learning yang modern, efisien, dengan kapasitas representasi lebih tinggi dari B0 namun ramah komputasi.
- **Keputusan:** Menggunakan `EfficientNetV2B2` pretrained ImageNet (bobot Keras Applications) dengan head khusus 10 kelas.
- **Konsekuensi:** Referensi literatur B2 adalah ~42 MB (~10,2 juta parameter) [2]; pada implementasi aktual proyek ini menggunakan Keras Applications dengan head `GAP + Dropout(0.3) + Dense(10, Softmax)`, bobot terlatih aktual berjumlah 8.783.464 parameter dengan ukuran berkas rilis `.keras` sebesar 45,15 MB. Pelatihan memakai dua fase: Feature Extraction (base frozen) dan Fine-Tuning (unfreeze 30 layer terakhir, BatchNormalization tetap frozen, LR rendah 1e-5).

## ADR-002: Pemilihan Model Baseline Custom CNN From Scratch
- **Tanggal:** 28 November 2026
- **Status:** Diterima
- **Konteks:** Diperlukan baseline pembanding yang dilatih dari bobot acak (from scratch) tanpa pretraining.
- **Keputusan:** Membangun arsitektur Custom CNN 3 blok konvolusi (32, 64, 128 filter, kernel 3×3, BatchNormalization, ReLU, MaxPooling 2×2) + GAP + Dense 128 + Dropout 0.3 + Softmax 10 kelas.
- **Konsekuensi:** Dilatih dari bobot acak (He normal) pada input identik 260×260×3 untuk menjaga komparabilitas dan fairness eksperimen.

## ADR-003: Protokol Split Anti-Leakage (Group-Aware Stratified Split)
- **Tanggal:** 29 November 2026
- **Status:** Diterima
- **Konteks:** Dataset PlantVillage memiliki foto berulang dari daun fisik yang sama (`leaf_id`) serta potensi duplikasi piksel, yang dapat menyebabkan data leakage jika di-split acak sederhana.
- **Keputusan:** Membentuk `group_id` melalui connected components dari kesamaan `leaf_id`, exact file sha256, dan RGB pixel hash. Menggunakan `StratifiedGroupKFold` untuk membagi dataset menjadi Train (~64%), Validation (~16%), dan Test (~20%) dengan 0 intersection overlap.

## ADR-004: Seleksi Model Berdasarkan Validation Macro-F1 (Bukan Test)
- **Tanggal:** 29 November 2026
- **Status:** Diterima
- **Konteks:** Menjaga integritas akademik agar test set tetap strictly unseen dan tidak bocor untuk proses tuning.
- **Keputusan:** Checkpoint terbaik dipilih murni berdasarkan metrik `val_macro_f1` (dengan tie-breaker `val_loss`). Test set hanya dievaluasi satu kali setelah protokol dan seleksi dikunci (`selection.json`).

## ADR-005: Eksekusi Pelatihan di Cloud GPU Tesla T4 via Google Colab & Parity Artifact Sync
- **Tanggal:** 29 November 2026
- **Status:** Diterima & Terverifikasi
- **Konteks:** Pelatihan transfer learning EfficientNetV2B2 pada 36.320 citra beresolusi 260×260 membutuhkan akselerasi GPU (TensorFlow dengan CUDA) yang tidak tersedia pada workstation lokal CPU-only.
- **Keputusan:** Mengotomatiskan eksekusi pipeline pelatihan penuh di Google Colab menggunakan instance Tesla T4 GPU (16 GB VRAM) melalui ego-browser. Seluruh artefak hasil eksperimen (metrik, matriks kebingungan, visualisasi kurva, split manifest, dan model rilis 45.15 MB) disinkronisasi ke workspace lokal secara langsung melalui endpoint runtime resmi Colab.
- **Konsekuensi:** Menghasilkan data empiris aktual tanpa simulasi/rekayasa angka. Uji reload parity pada release model membuktikan deviasi numerik absolut adalah 0.0 (`parity_pass: true`). Seluruh deliverable laporan akademik dan presentasi dibangun di atas data riil tersebut.
