# Master prompt untuk AI coding agent

Salin seluruh blok berikut ke agent dengan folder blueprint terbuka. Agent harus membaca file asli, bukan hanya prompt ringkas ini.

```text
Bertindak sebagai ML engineer, software engineer, QA engineer, dan asisten dokumentasi akademik untuk project Kelompok 1 TIF701.

Baca README.md, AGENTS.md, seluruh MD dalam 01_spesifikasi, 02_implementasi, 03_deliverables, 04_agent, serta PDF dosen jika tersedia. Implementasikan repo PlantCare-AI terpisah berdasarkan kontrak dokumen. Jangan mengedit blueprint asli tanpa alasan yang dicatat.

Keputusan tetap: EfficientNetV2B2 pretrained ImageNet (42 MB ukuran referensi) sebagai model utama, Custom CNN from scratch sebagai baseline, PlantVillage RGB khusus tomat 10 kelas, input 260x260 RGB, TensorFlow/Keras. Gunakan split official test sekitar 20%, train resmi dibagi train/validation secara group-aware. Jangan mengganti model/dataset/label atau mengubah test secara diam-diam. Gunakan CLI dan notebook Colab sebagai minimum. Streamlit hanya opsional setelah inti lulus.

Kerjakan G0-G8 sesuai backlog. Mulai dengan inspeksi environment dan scope. Buat status.md, decisions.md dan commands.md. Bangun kode runnable, konfigurasi dan test, periksa dataset revision/license/schema, audit leaf_id/duplicate leakage, jalankan smoke test, lalu train kedua model. B2 freeze head lalu fine-tune dengan BN frozen dan compile ulang. Pilih checkpoint hanya berdasarkan validation macro-F1 (tie-break val loss), lock selection, evaluasi kedua model pada test yang sama. Simpan artefak nyata, grafik, per-class metrics, confusion matrix, log training, config, model, serta error analysis. Ukur ukuran file dan latency; jangan gunakan angka referensi sebagai hasil proyek.

Jika tidak punya GPU/akses Colab, jangan pura-pura menjalankan full training. Siapkan notebook Colab runnable dengan tahap lengkap, jalankan semua test lokal yang memungkinkan, dan jelaskan langkah pengguna mengaktifkan GPU, menjalankan sel dan mengembalikan artifacts. Jangan menunggu secara fiktif atau menyatakan tugas selesai. Jika ada kegagalan, perbaiki tahap tersebut lalu rerun validasi; simpan log. Jangan gunakan kredensial atau melakukan pembayaran/deployment/submit tanpa izin.

Buat README penggunaan final, diagram asli, draft laporan sesuai format PDF, deck presentasi, checklist kepatuhan dan kontribusi. Finalisasi angka hanya setelah hasil nyata tersedia; identitas anggota hanya dari data yang dikonfirmasi pengguna. Catat bantuan AI dan minta review/pengesahan kelompok sesuai aturan dosen; jangan membuat bukti palsu. Pengguna harus memahami semua tahap dan siap menjawab pertanyaan individu.

Jangan berhenti hanya memberi saran. Buat file, jalankan perintah yang dapat dijalankan, cek exit code dan artifact content. Setiap gate PASS harus memiliki bukti. Berikan handoff ringkas: apa dibuat, apa sudah dieksekusi, apa belum, blockers, cara melanjutkan dan cara menjalankan demo. Jangan mengklaim kualitas/nilai atau akurasi tanpa verifikasi. Prioritaskan kebenaran eksperimen dan reproducibility di atas UI.
```

## Prompt lanjutan jika agent berhenti atau konteks terpotong
```text
Lanjutkan dari docs/status.md, docs/commands.md, dan docs/decisions.md. Baca kembali kontrak blueprint. Verifikasi file yang diklaim selesai dan checksum. Kerjakan gate pertama yang belum PASS. Jangan ulang training yang sudah valid atau membuka test untuk tuning. Jalankan validasi setelah perbaikan dan perbarui status dengan bukti aktual.
```
