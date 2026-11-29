# Presentasi, demonstrasi dan pemahaman individu

Presentasi wajib sesuai PDF; PPTX adalah media praktis yang diusulkan, jumlah slide dan durasi tidak ditetapkan. Konfirmasi batas waktu dosen. Buat deck ringkas 10–12 slide, tidak perlu teks panjang.

| Slide | Isi |
|---|---|
| 1 | Judul, identitas kelompok dan dosen |
| 2 | Masalah, tujuan, batasan |
| 3 | Dataset dan kelas, sumber/lisensi |
| 4 | Distribusi, preprocessing dan split antileakage |
| 5 | Alur sistem |
| 6 | Arsitektur Custom CNN vs B2, alasan B2 |
| 7 | Skenario training, hardware dan hyperparameter |
| 8 | Grafik train/validation aktual |
| 9 | Metrik test, confusion matrix, perbandingan |
| 10 | Contoh kesalahan, generalisasi dan keterbatasan |
| 11 | Demonstrasi CLI/notebook atau Streamlit opsional |
| 12 | Kesimpulan, kontribusi dan referensi utama |

## Script demo
1. Tunjukkan kode dan konfigurasi; jelaskan bahwa model bukan API eksternal.
2. Tunjukkan manifest/audit bahwa split tidak overlap; tampilkan grafik riwayat training aktual.
3. Tunjukkan hasil test kedua model dan cara membaca confusion matrix.
4. Jalankan prediksi dari bundle terlatih pada satu sampel baru/terpisah. Jelaskan output dan confidence, bukan diagnosis pasti.
5. Tunjukkan contoh gagal atau kesalahan model bila tersedia dan keterbatasan domain. Jalankan invalid image test bila waktu memungkinkan.
6. Siapkan cadangan offline: bundle, dependencies yang sudah terpasang, gambar berizin, screenshot/log atau rekaman demonstrasi aktual. Jangan merekam demo palsu. Tidak perlu retrain penuh di depan dosen.

## Pertanyaan dosen dan pokok jawaban (anggota harus memahami)
- Kenapa CNN? Konvolusi mempelajari fitur spasial seperti bercak, tekstur, pola daun.
- Kenapa B2 42 MB? Parameter efisien dan pretraining; ukuran referensi, aktual diukur. B2 tidak dijamin terbaik; hasil dibandingkan.
- Apa beda baseline dan transfer learning? Baseline random, B2 bobot ImageNet lalu head dan fine-tune.
- Kenapa tiga split? Training fit weights, validation pilih checkpoint/hyperparameter, testing ukur generalisasi akhir.
- Data leakage? Foto daun fisik sama di split berbeda menaikkan performa semu; cegah dengan grup/hash.
- Kenapa input 260? Resolusi lazim B2, diterapkan konsisten pada kedua model; biaya komputasi dicatat.
- Kenapa Softmax dan sparse CE? Multiclass eksklusif dengan label integer.
- Mengapa macro-F1? Semua kelas punya bobot setara meski imbalance.
- Apa overfitting? Model terlalu menyesuaikan train, validasi memburuk; lihat kurva aktual.
- Apakah 99% pasti di kebun? Tidak, domain shift dan kualitas gambar memengaruhi.
- Apa kontribusi kamu? Jawab dengan pekerjaan dan bukti nyata, jangan hafalkan klaim agent.

Agent menyiapkan speaker notes yang mengutip nilai aktual, serta lembar latihan. Setiap anggota review dan praktik sebelum presentasi. Jika belum dilatih, buat template deck saja, bukan slide hasil final.
