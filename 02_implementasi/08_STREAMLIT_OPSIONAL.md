# Streamlit opsional — spesifikasi UI lokal

**Keputusan:** Streamlit bukan persyaratan dosen dan tidak dibutuhkan untuk training. Implementasikan hanya setelah G6 jika pengguna menginginkan demonstrasi berbasis web. Jangan membangun SPA, database, FastAPI, login atau deployment cloud untuk tugas ini.

## UI minimum
Satu halaman dengan nama PlantCare AI, keterangan bahwa model hanya 10 kelas daun tomat, pilihan model bila dua bundle tersedia, uploader JPG/PNG, preview gambar, tombol Prediksi, label prediksi + skor Softmax, top-3/seluruh 10 kelas opsional, waktu inferensi, disclaimer dan sumber dataset. Tab evaluasi opsional membaca `results/final` aktual dan menampilkan confusion matrix, kurva dan metrik dua model. Bila artefak belum ada, tampilkan pesan belum tersedia, jangan menampilkan angka simulasi sebagai hasil.

## Desain teknis
- `demo/app.py` import fungsi inference yang sama dengan CLI, jangan duplikasi resize, label atau normalisasi.
- Cache model via `st.cache_resource` dengan key model path/sha; jangan cache gambar pribadi secara persisten. Upload in memory dan validasi byte size, piksel, format; reject error dengan `st.error`. `st.file_uploader` tipe jpg/jpeg/png, validasi isi tetap wajib.
- Use `st.button` untuk memulai prediksi, output top-k dengan nilai aktual; `st.image` preview, `st.progress` jika menampilkan skor 0..1. Tidak ada klaim diagnosis. Jika model file belum ada, tampilkan cara mendapat bundle dan disable predict.
- Halaman responsif sederhana, judul dan label Bahasa Indonesia; kontras dan aksesibilitas baik. Tidak menggunakan API AI eksternal. Model dimuat sekali, tidak retrain saat aplikasi dibuka.

## Cara menjalankan setelah jadi
```bash
python -m pip install -e .
python -m pip install -r requirements-demo.txt
python -m streamlit run demo/app.py --server.address 127.0.0.1 --server.port 8501
```
Agent membuat `requirements-demo.txt` dengan versi Streamlit yang telah diuji. Buka http://localhost:8501, upload gambar daun tomat, klik Prediksi, lihat output. Tekan Ctrl+C untuk berhenti. Jika port dipakai, gunakan port lain. Jangan membuat tunnel/ngrok atau deployment publik tanpa persetujuan. Jalankan di PC lokal, bukan sebagai layanan web yang menghindari kebijakan Colab.

## Acceptance criteria
- Streamlit app startup berhasil dan halaman dapat dibuka.
- Gambar valid menghasilkan output yang konsisten dengan CLI untuk bundle yang sama.
- Missing model, corrupt image, upload terlalu besar tidak crash.
- Tidak menampilkan metrik yang tidak dihitung atau foto pribadi di log.
- Jika UI tidak dibangun, tandai OPTIONAL-SKIPPED; CLI demo tetap wajib dan tidak menurunkan kepatuhan PDF.
