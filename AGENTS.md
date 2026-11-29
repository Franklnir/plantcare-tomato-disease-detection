# AGENTS.md — instruksi mengikat untuk coding agent

## Tujuan
Implementasikan proyek TIF701 kelompok 1 dari nol, reproducible, dapat dilatih dan diuji secara nyata. Dokumen spesifikasi ini bukan klaim implementasi. Bangun dua model: Custom CNN from scratch dan EfficientNetV2B2 transfer learning. Jangan mengganti B2 dengan B0, YOLO, LLM atau model penyakit daun yang sudah siap prediksi tanpa persetujuan pengguna.

## Prioritas aturan
1. PDF dosen dan integritas akademik.
2. Keputusan eksplisit pengguna (B2 42 MB), lalu kontrak dalam blueprint.
3. Perubahan teknis minor yang diperlukan: dokumentasikan alasannya di `docs/decisions.md`.
4. Fitur tambahan tidak boleh memblokir inti. Default CLI; Streamlit opsional.

## Protokol eksekusi
- Periksa filesystem, Git, Python, GPU, akses jaringan, ruang disk, dan runtime yang tersedia. Jangan mengasumsikan ada GPU/Google Drive atau kredensial.
- Baca semua MD, buat backlog dan status gate di repositori implementasi, kemudian tulis kode dan jalankan perintah; jangan berhenti pada skeleton atau pseudocode jika lingkungan mendukung.
- Satu konfigurasi eksperimen versioned, satu class map, satu manifest split, satu kontrak input. Semua tahap harus memakai sumber yang sama.
- Simpan bukti proses (command, exit code, log, versi, konfigurasi, checksum, artifact path). Status `PASS` hanya jika hasil diperiksa. Status `BLOCKED` jika tidak bisa dijalankan; jangan membuat output palsu.
- Jangan meminta rahasia melalui kode atau menyimpan token di Git. Jangan membeli kuota, mengubah akses repositori menjadi publik, melakukan deployment eksternal, atau mengirim tugas tanpa persetujuan.
- Jangan melakukan training penuh sebelum audit split dan smoke test lulus. Jangan menggunakan testing untuk tuning atau pemilihan model. Pilih kandidat berdasarkan validation macro-F1 dengan tie-break validation loss, kemudian bekukan protokol.
- Jangan membuat klaim akurasi/kecepatan/ukuran final tanpa hasil ukur. Angka publik dari paper adalah konteks, bukan hasil kelompok.
- Pastikan dataset resmi, lisensi dan sumber terverifikasi; jangan mengganti loader dengan dataset tak jelas. Jika metadata grup tidak bisa diverifikasi, blok eksperimen final.
- Jangan membuat file PDF final dengan tabel hasil kosong seolah selesai. Draft boleh bertanda `BELUM DIUKUR` dan tidak boleh diberi status final.
- Anggota wajib menjalankan/meninjau hasil, memahami model, menuliskan bantuan AI dan kontribusi nyata. Jangan mengarang nama/NIM/peran atau bukti individu.

## Definition of done
Gate G0–G8 lulus sesuai backlog, termasuk dataset audit, dua model terlatih (atau pengecualian baseline disetujui dosen dan dicatat), metrik testing aktual, model reload parity, demo, dokumentasi dan audit kepatuhan. Jika akses GPU terbatas, hasil kerja tetap parsial; serahkan notebook siap jalan dan instruksi kelanjutan, bukan laporan final palsu.
