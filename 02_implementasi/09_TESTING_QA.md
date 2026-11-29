# QA, test plan dan acceptance gates

Agent wajib membuat automated tests dengan fixture kecil (bukan dataset test final), menjalankan dan menyimpan hasil pytest. Unit test tidak membuktikan akurasi model; evaluasi terpisah.

| ID | Test | Expected |
|---|---|---|
| T01 | Manifest schema dan path traversal | Kolom valid, path tidak keluar data root |
| T02 | Missing/corrupt image | Error atau karantina terlog |
| T03 | Label alias/unknown | Mapping eksplisit, unknown ditolak |
| T04 | Duplicate hash lintas split | Audit gagal |
| T05 | Leaf/group overlap lintas split | Audit gagal |
| T06 | Kelas hilang dari split | Audit gagal atau protokol perbaikan sebelum training |
| T07 | Split deterministic seed | Hash manifest sama pada input sama |
| T08 | Preprocess RGB, grayscale, RGBA | RGB 260×260 float32, 0–255 |
| T09 | No double normalization | CNN internal scale, B2 internal preprocessing, input parity |
| T10 | Augmentasi | Train stochastic; validation/inference deterministic |
| T11 | Model forward pass | Shape N×10, finite, sum ~1 |
| T12 | Frozen B2 head stage | Base trainable count 0, head trainable |
| T13 | Fine-tune B2 | Eligible upper layers trainable; BN frozen; recompile |
| T14 | Training smoke | Loss finite, history logged, save/load berhasil |
| T15 | Validation macro-F1 callback | Cocok sklearn pada fixture, callback order benar |
| T16 | Select protocol | Reject test inputs/invalid lock; tie-break konsisten |
| T17 | Metrics synthetic known labels | Accuracy/macro F1/count sesuai perhitungan referensi |
| T18 | Prediction alignment | Semua sample_id test unik, CM sum N |
| T19 | Model reload parity | Argmax sama, toleransi float terdokumentasi |
| T20 | CLI valid dan invalid inputs | Exit code sesuai, pesan jelas |
| T21 | Class map/metadata mismatch | Fail closed, bukan salah label |
| T22 | Resume config/hash mismatch | Reject, tidak overwrite run |
| T23 | README clean install | Perintah aktual berhasil di environment yang diuji |
| T24 | Secrets dan file size | Tidak ada token, data raw/model besar tidak masuk git tanpa izin |
| T25 | Streamlit (opsional) | Valid upload, error invalid, parity CLI |

## Integration test
Jalankan `prepare -> audit-data -> split -> audit-split -> smoke -> train A/B -> select -> evaluate -> export -> predict` dengan data/artefak nyata. Simpan commands/exit status. Jalur fixture end-to-end terpisah tidak boleh menghasilkan status final training. Test final data tidak dipakai sebagai unit test tuning.

## Release criteria
Tidak ada critical issue terbuka pada leakage, evaluasi, keamanan file, mapping atau model load. Minimal semua test wajib lulus pada environment tersedia; jika test belum dijalankan, tulis NOT_RUN. Catat unsupported platform. Buat `qa_report.md` berisi tanggal, commit, test counts, failed/skipped/reason, log paths dan hasil verifikasi. Jangan menulis PASS hanya karena kode terlihat benar.
