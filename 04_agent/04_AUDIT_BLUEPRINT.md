# Audit kualitas blueprint dan batas klaim

Blueprint ditargetkan sebagai spesifikasi agent yang lengkap dan dapat diverifikasi, bukan aplikasi yang sudah diuji. Rubrik internal di bawah adalah penilaian desain, bukan bobot resmi dosen dan bukan jaminan skor 9,5/10. Bobot resmi terpisah dalam matriks PDF.

| Dimensi | Bobot desain | Kriteria |
|---|---:|---|
| Traceability tugas | 20 | Semua R01–R20 dipetakan ke gate/artefak |
| Dataset & leakage | 20 | Sumber/revision/lisensi, grup, hash, test lock |
| Model & eksperimen | 20 | B2 42 MB, baseline, hyperparameter, fairness, selection |
| Evaluasi & reproducibility | 15 | Metrik wajib, per-class, log, config, checkpoint |
| Operasional agent | 15 | Struktur, perintah, gate, recovery, handoff |
| Luaran & etika | 10 | PDF format, referensi, presentasi, review dan AI disclosure |

Target desain 95/100, tetapi skor faktual hanya dapat ditetapkan setelah reviewer independen memeriksa blueprint dan agent berhasil mengimplementasikan kontrak. Validasi dokumen meliputi indeks, link internal, file encoding, struktur ZIP, konsistensi model/split/input/format laporan. Tidak menguji kode yang belum dibuat, tidak mengunduh dataset/model, tidak menjalankan training. Keterbatasan: akses GPU, dataset schema/revision, identitas anggota, persetujuan scope, deadline, durasi presentasi dan hasil eksperimen belum dikonfirmasi.

## Checklist audit agent
- [ ] Model B2 tetap, bukan B0; ukuran 42 MB hanya referensi.
- [ ] 10 kelas tomat diverifikasi, label map tunggal.
- [ ] Split berdasarkan group, test tidak digunakan untuk tuning.
- [ ] Pipeline preprocessing sama pada training/inferensi, tidak double normalize.
- [ ] Baseline dan B2 benar-benar dilatih; output aktual, bukan simulasi.
- [ ] Semua metrik wajib, kurva dan error analysis tersedia.
- [ ] CLI demo cukup; Streamlit opsional dan teruji bila dipakai.
- [ ] Format laporan 1,15, bukan 1,5; TNR 12, margin 2,5 cm, 10–15 halaman isi.
- [ ] ≥8 rujukan aktual, kontribusi nyata, AI disclosure, tidak ada placeholder final.
- [ ] Gate dan log diverifikasi, paket siap diperiksa dosen.
