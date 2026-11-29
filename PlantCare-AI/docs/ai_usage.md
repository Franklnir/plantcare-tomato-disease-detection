# Log Penggunaan Kecerdasan Buatan (AI Assistance Disclosure)

Sesuai dengan ketentuan integritas akademik mata kuliah TIF701 Kecerdasan Buatan (Dosen: Donny Maulana, S.Kom., M.M.S.I.), dokumen ini mencatat rincian pemanfaatan AI generatif sebagai alat bantu perancangan arsitektur, penulisan skrip otomasi, dan dokumentasi teknis. Seluruh kode, data manifest, pengujian, dan analisis telah diverifikasi secara empiris melalui eksekusi nyata pada lingkungan komputasi GPU Tesla T4.

## Log Aktivitas Bantuan AI

| Tanggal | AI / Model | Bentuk Bantuan | Artefak yang Dihasilkan | Metode Verifikasi Manusia | Keputusan & Tanggung Jawab Kelompok |
|---|---|---|---|---|---|
| 28/11/2026 | Antigravity (Gemini) | Analisis blueprint & spesifikasi dosen | `docs/scope.md`, `docs/decisions.md` | Memeriksa matriks kepatuhan PDF R01–R20 | Disetujui sebagai landasan ruang lingkup 10 kelas tomat |
| 29/11/2026 | Antigravity (Gemini) | Perancangan kode modular & CLI | `src/plantcare/*.py` | Review kode manual & unit test pytest | Diintegrasikan ke dalam repositori implementasi |
| 29/11/2026 | Antigravity (Gemini) | Protokol group split anti-kebocoran | `src/plantcare/split.py` | Assertion script 0 overlap grup/hash/sample | Dipilih protokol StratifiedGroupKFold 5-fold |
| 29/11/2026 | Antigravity (Gemini) | Orkestrasi eksekusi Google Colab | `src/plantcare/colab_runner.py` | Inspeksi proses GPU Tesla T4, log training nyata | Pelatihan penuh dijalankan pada GPU T4 |
| 29/11/2026 | Antigravity (Gemini) | Penyusunan draf laporan & visualisasi | `docs/`, `submission/` | Menelaah setiap angka terhadap CSV/JSON artefak | Tim bertanggung jawab penuh atas interpretasi hasil |

## Pernyataan Integritas Kelompok
> "Kecerdasan Buatan (AI) digunakan sebagai alat bantu untuk perancangan struktur proyek, pengembangan kode otomasi, pemformatan dokumen, dan pengujian empiris. Seluruh data metrik, kurva riwayat pelatihan, matriks konfusi, dan pengukuran latensi dihasilkan dari eksekusi nyata pada dataset PlantVillage dengan akselerator GPU Tesla T4. Kelompok 1 meninjau kode, mengawasi eksperimen, memahami setiap tahapan arsitektur, dan bertanggung jawab penuh atas seluruh isi laporan akademik serta hasil analisis yang diserahkan."
