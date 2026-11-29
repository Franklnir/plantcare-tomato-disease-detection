# Split antikebocoran dan preprocessing

## Kebijakan split
Pertahankan official test ~20% bila schema dan metadata valid. Ambil validation sekitar 20% dari official train memakai split terkelompok, menghasilkan sekitar 64/16/20 keseluruhan. Rasio bukan syarat angka tetap. Jika official split tidak tersedia atau konflik tak bisa diselesaikan, stop; gunakan custom stratified group split tiga arah hanya setelah keputusan dicatat dan test baru dikunci sebelum training.

Algoritme:
1. Mulai dari manifest bersih. Gabungkan keterkaitan leaf_id, hash file/pixel identik, dan near-duplicate terverifikasi menjadi connected components (`group_id`). Jangan mengasumsikan leaf_id unik lintas label jika metadata menunjukkan sebaliknya; periksa.
2. Jika komponen menyeberangi official train/test, karantina seluruh komponen atau lakukan kebijakan resmi terdokumentasi sebelum model dilatih; jangan memindahkan sebagian foto ke test berdasarkan prediksi.
3. Pertahankan official test yang telah lolos audit. Untuk train/validation, gunakan StratifiedGroupKFold 5 fold (ambil fold validation yang ditentukan sebelum training, mis. fold 0 seed 42) atau algoritme stratified group split deterministik yang tervalidasi. Cek 10 kelas ada di semua split; bila tidak, ubah strategi dengan data distribusi saja dan catat sebelum training.
4. Tulis manifest sorted stable, checksum; simpan seed, rasio dan distribusi actual. Semua model memakai manifest yang sama. Jangan split ulang setiap run.
5. Assertion intersection `leaf_id`, `group_id`, `sample_id`, sha256 dan hash piksel kosong antar split; total unik sama dengan data yang diterima; kelas ID valid; tidak ada file hilang. G3 gagal bila salah satu assertion gagal.
6. Test dikunci: training/tuning tidak menerima path test, jangan mengevaluasi test sebelum selection frozen. Demo sampel test setelah evaluasi final diperbolehkan, beri label asal.

## Preprocessing dan pipeline
- Decode aman, EXIF transpose jika relevan dan konsisten, convert RGB, resize 260×260 bilinear dengan kebijakan distorsi yang dicatat. Float32 0–255 sebagai kontrak input sebelum model.
- Custom CNN: `Rescaling(1./255)` di dalam model. B2: `include_preprocessing=True` dengan input 0–255; jangan membagi 255 lagi atau menambahkan preprocess lain. Dokumentasi Keras menyatakan preprocess_input pass-through saat preprocessing internal aktif.
- Training-only augmentasi yang masuk akal: horizontal flip, rotasi kecil (mis. ±10–15°), zoom ±10%, kontras terbatas. Hindari perubahan hue drastis yang merusak ciri penyakit. Tempatkan layer augmentasi dalam model sebelum rescaling/backbone; Keras hanya mengaktifkannya saat training. Validation/test/predict deterministik.
- `tf.data`: path/label, map decode resize parallel, shuffle train dengan seed, batch (drop_remainder=False), prefetch AUTOTUNE. Validation/test tidak shuffle. Cache hanya jika RAM/disk memadai; jika cache, letakkan sebelum augmentasi stochastic dan catat.
- Class imbalance: baseline default tanpa weighting untuk kedua model; jika validation macro-F1 buruk karena minoritas, jalankan eksperimen train-only class weights `N/(K*n_c)` dengan kebijakan setara; jangan oversample validation/test. Laporkan pilihan dan alasan. Default yang diubah hanya lewat config versioned.

## Gate G3
Simpan `split_audit.json` dengan setiap assertion dan jumlah pelanggaran, `split_distribution.csv`, `manifest_checksums.json`, grafik split per kelas. Bila validation/test kehilangan kelas, jangan menyembunyikannya. Tidak ada hasil test yang digunakan untuk menyesuaikan model.
