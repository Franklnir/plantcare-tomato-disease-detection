# Laporan akademik — kontrak penulisan

Sesuai Bagian C PDF dosen: 10–15 halaman isi, tidak termasuk sampul, daftar isi, daftar pustaka dan lampiran. A4, Times New Roman 12 pt, spasi 1,15, margin 2,5 cm semua sisi, Bahasa Indonesia akademik. PDF wajib; DOCX sumber opsional untuk revisi. Gunakan teks hitam, penomoran dan heading konsisten sebagai pilihan desain. Tabel/gambar diberi nomor, caption dan sumber, semua dirujuk dalam teks. Jangan mengecilkan font untuk memenuhi halaman secara artifisial. Buat dan render PDF untuk memeriksa page break, teks terpotong, gambar terbaca, margin serta jumlah halaman isi.

## Sampul dan kontribusi
Judul resmi (atau judul revisi yang sudah disetujui), nama mata kuliah TIF701, dosen, program studi S1 Teknik Informatika, kelompok 1, tahun akademik, nama/NIM aktual yang dikonfirmasi. Jangan mengarang anggota. Lembar kontribusi menyebut peran, bagian laporan dan bukti kerja. Daftar isi dan daftar gambar/tabel jika diperlukan.

## Struktur isi (alokasi usulan total 13 halaman)
| Bagian | Halaman usulan | Isi dan bukti |
|---|---:|---|
| 1. Pendahuluan dan Identifikasi Masalah | 1–2 | Latar penyakit daun, urgensi, pengguna, rumusan masalah, tujuan, batasan tomat |
| 2. Landasan Teori dan Studi Literatur | 2 | CNN, konvolusi/pooling/aktivasi, transfer learning, EfficientNetV2, riset terdahulu, gap dan alasan B2 |
| 3. Dataset dan Pra-pemrosesan | 2 | Sumber/lisensi/revision, kelas, jumlah aktual, EDA, distribusi, kualitas, split grup, augmentasi/imbalance |
| 4. Perancangan Sistem dan Arsitektur Model | 2 | Diagram alur, dua arsitektur, input/output, layer/neuron, aktivasi, loss, optimizer, konfigurasi |
| 5. Implementasi dan Skenario Eksperimen | 2 | Hardware/software aktual, config, hyperparameter, training A/B1/B2, baseline, validation, cara menjalankan |
| 6. Hasil, Evaluasi, dan Analisis | 3 | Kurva, tabel metrik, CM, contoh prediksi, error analysis, over/underfitting, trade-off |
| 7. Kesimpulan, Keterbatasan, dan Pengembangan | 1 | Jawaban tujuan berbasis hasil, domain shift, risiko, usulan pengembangan |
| 8. Daftar Pustaka dan Lampiran | di luar isi | ≥8 sumber valid, sitasi, kode/config, kontribusi, screenshot/demo |

Alokasi perkiraan; hitung halaman setelah layout. Jangan menyebut hasil sebelum eksperimen nyata. Gunakan sitasi IEEE bernomor konsisten sesuai urutan kemunculan sebagai pilihan format (PDF tidak menetapkan gaya); ikuti gaya dosen jika ada.

## Isi hasil wajib
Tabel perbandingan dua model dengan nilai aktual yang ditarik dari CSV/JSON. Cantumkan test N, definisi macro/weighted, confusion matrix, kurva train/val dan penjelasan. Sertakan contoh prediksi benar/salah dengan label sumber. Jika hasil rendah tetap laporkan; jangan mengarang penelitian atau menjanjikan akurasi tinggi. Diagram asli/dirancang ulang kelompok; jangan salin diagram artikel tanpa atribusi.

## Daftar lampiran
README dan perintah, link repositori sah, model/checkpoint bila diizinkan, config, split audit dan tabel hasil, contoh screenshot, rincian kontribusi, log bantuan AI, bukti demonstrasi. Tidak menyertakan token, data pribadi yang tidak perlu atau semua citra berlisensi tanpa kebutuhan.

## Gate G7
Audit nomor tabel/gambar, sitasi cocok daftar pustaka, 8+ rujukan yang benar-benar digunakan, format dan halaman isi sesuai, tabel angka cocok artefak, identitas dikonfirmasi. Draft sebelum training boleh dibuat, setiap kolom hasil ditandai belum diukur; jangan submit draft sebagai laporan final.
