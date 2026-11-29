# Paket pengumpulan dan audit akhir

## Luaran wajib sesuai PDF
1. Laporan akhir PDF (format dan isi mengikuti Bagian C).
2. Source code runnable, README instalasi dan eksekusi; konfigurasi eksperimen; ZIP atau repositori sesuai instruksi dosen.
3. Model terlatih/checkpoint bila ukuran dan lisensi memungkinkan; jika tidak, dokumentasikan cara akses/rekonstruksi yang sah.
4. Dokumentasi dataset (sumber, lisensi, N, kelas, split).
5. Visualisasi hasil dan metrik evaluasi.
6. Presentasi kelompok dan demo singkat inferensi/prediksi. PPTX/rekaman adalah media pendukung; konfirmasi format file/durasi pengumpulan.

## Paket yang disarankan
```text
submission/
  Kelompok_01_TIF701_Laporan.pdf
  Kelompok_01_TIF701_Source.zip
  Kelompok_01_TIF701_Presentasi.pptx
  Model_Access.md
  manifest.json
```
Source ZIP berisi source, config, README, lockfile, notebook, dokumentasi dataset, manifest split bila lisensi/privasi mengizinkan, hasil eksperimen, dan petunjuk model. Jangan masukkan venv, cache, raw dataset besar, `.git`, credentials, user path atau file pribadi. Model bundle dipisah bila besar; tautan harus benar-benar accessible dosen dengan izin yang tepat. Jangan mengubah visibility repo atau mengunggah data tanpa persetujuan.

## Manifest penyerahan
Nama file, jenis, SHA256, byte size, run_id/revision (jika relevan), status verified/blocked, instruksi akses. Verifikasi ZIP bisa diekstrak, README run dari clean folder, link valid, model checksum benar, PDF terbuka, PPTX terbuka, angka konsisten antara laporan/deck/results, tidak ada placeholder atau identitas palsu.

## Checklist final
- [ ] Judul/scope dan anggota dikonfirmasi.
- [ ] Dua model dan eksperimen lulus; atau pengecualian baseline dicatat dengan persetujuan dosen.
- [ ] Test terkunci, audit leakage lulus, semua metrik aktual.
- [ ] Kontribusi dan log AI sudah direview anggota.
- [ ] Laporan 10–15 halaman isi, TNR 12, 1,15, margin 2,5 cm, 8+ referensi.
- [ ] Kode/README/config/notebook dan model dapat digunakan.
- [ ] Presentasi dan demo diuji, masing-masing anggota siap menjawab.
- [ ] Deadline, format penyerahan, dan akses dosen dikonfirmasi.

Agent menyerahkan paket kepada pengguna untuk review, tidak melakukan submit otomatis. Gate G8 hanya PASS jika semua syarat berlaku terverifikasi. Jika ada blocker, serahkan artefak yang sudah jadi dan daftar langkah manual yang tepat.
