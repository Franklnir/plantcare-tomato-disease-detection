# Status, recovery dan handoff agent

Buat `docs/status.md` di repo implementasi dan perbarui setelah setiap gate. Status yang diperbolehkan: TODO, IN_PROGRESS, PASS, FAIL, BLOCKED, NOT_RUN, OPTIONAL-SKIPPED. Tidak ada PASS tanpa bukti. Gunakan waktu aktual dan run ID.

| Gate | Status | Bukti/path | Kendala | Tindakan berikut |
|---|---|---|---|---|
| G0 | TODO | — | — | baca scope |
| G1 | TODO | — | — | setup |
| G2 | TODO | — | — | dataset |
| G3 | TODO | — | — | split audit |
| G4 | TODO | — | — | train |
| G5 | TODO | — | — | test |
| G6 | TODO | — | — | export/demo |
| G7 | TODO | — | — | dokumentasi |
| G8 | TODO | — | — | audit |

## Log perintah
`docs/commands.md` atau JSONL: timestamp, cwd, command (redact secret), exit code, stdout/stderr log path, artifact paths, environment. Catat failure dan retry; jangan menimpa run lama. `docs/decisions.md`: ID, keputusan, alasan, alternatif, pengaruh fairness, status persetujuan. Jangan mengarang keluaran shell.

## Handoff jika agent tidak bisa mengakses Colab
1. Beri pengguna ZIP/repo kode + notebook `01_colab_pipeline.ipynb` yang sudah diperiksa secara lokal.
2. Jelaskan buka Colab, pilih GPU, upload/clone repo aktual, run setup/dataset/audit/smoke/training/evaluation/export berurutan.
3. Beri daftar artefak yang perlu diunduh: runs/, results/final/, models/release/, config/manifests, logs/env, data card. Jangan meminta data pribadi atau akses Drive keseluruhan.
4. Pengguna memberikan ZIP artefak hasil Colab kepada agent. Agent verifikasi hashes, log, status, metrik dan prediksi sebelum menyelesaikan laporan.
5. Jika runtime putus, ikuti resume protocol; jangan mengulang seluruh training bila checkpoint valid. Jika checkpoint tidak memadai, buat run baru dan catat.

## Handoff akhir
Ringkasan singkat: repo path, model/dataset revision, gate counts, apa telah diuji, metrik final aktual bila tersedia, cara run predict, cara demo opsional, file pengumpulan, known issues, pekerjaan manual tersisa. Jangan menyebut nilai dosen pasti atau skor mutu aplikasi tanpa audit. Pengguna memeriksa dan memutuskan submission.
