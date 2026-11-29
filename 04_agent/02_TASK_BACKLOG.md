# Backlog eksekusi dan gate

Urutan wajib; agent boleh mengerjakan dokumen awal secara paralel, tetapi tidak boleh melewati gate data sebelum training. Status awal semua TODO. Wajib vs opsional mengikuti matriks dosen.

| Gate | Task IDs | Pekerjaan | Acceptance / bukti |
|---|---|---|---|
| G0 | 001–004 | Baca instruksi, scope, keputusan model, identitas pending | scope.md, decisions.md, status.md, matriks R01–R20 |
| G1 | 005–010 | Repo, dependensi, CLI, config, env check, notebook dasar | install/import/CLI help, log environment, version lock, tes awal |
| G2 | 011–016 | Pin dataset, akuisisi, mapping kelas, EDA, duplicates, lisensi | manifest all, data card, exclusions, grafik aktual, audit valid |
| G3 | 017–020 | Group split, audit intersections, preprocessing, class map | 10 kelas semua split, 0 overlap, checksum, tests preprocessing |
| G4 | 021–029 | Model A/B, smoke, train A, B head, B fine-tune, checkpoint, log, selection | history aktual, model summary, dua model runnable, selection locked |
| G5 | 030–034 | Final test, metrics, CM, plots, error analysis | predictions lengkap, macro/weighted/per-class, comparison, analysis |
| G6 | 035–039 | Export, reload parity, CLI predict, README, opsi Streamlit | bundle valid, prediksi nyata, invalid input ditangani, UI optional |
| G7 | 040–045 | Laporan, diagram, referensi, PPT, kontribusi, rehearsal | PDF format sesuai, 8+ rujukan, deck/demo, review manusia |
| G8 | 046–050 | QA final, clean install, packaging, manifest, handoff | pytest log, artefak valid, checksum, checklist dosen, review pengguna |

## Tugas rinci prioritas kritis
- 001 PDF/ketentuan; 002 scope; 003 keputusan; 004 backlog/status. Bila persetujuan judul belum ada, gunakan judul resmi dan tandai pembatasan tomat sebagai usulan.
- 005 init repo; 006 dependency check; 007 config loader/validation; 008 CLI skeleton; 009 notebook; 010 test env/fixture.
- 011 pin revision; 012 acquire data; 013 canonical label map; 014 validate files; 015 dedup/groups; 016 EDA/data card.
- 017 split; 018 leakage audit; 019 tf.data/augmentation; 020 tests preprocessing and hash locks.
- 021 custom CNN; 022 B2; 023 smoke; 024 train A; 025 train B1; 026 fine-tune B2; 027 checkpoint/resume; 028 logs/summaries; 029 select validation.
- 030 predict test; 031 metrics; 032 figures; 033 error analysis; 034 compare time/size and optional external evaluation.
- 035 export; 036 parity; 037 CLI; 038 README; 039 Streamlit optional.
- 040 report; 041 diagrams; 042 references; 043 slide deck; 044 contributions/AI disclosure; 045 demo rehearsal (human).
- 046 automated tests; 047 clean install; 048 ZIP/repo packaging; 049 manifest/checklist; 050 user handoff/approval.

## Stop conditions
Stop full run at corrupt source, missing leaf mapping, split leak, missing class, nonfinite loss, missing pretrained B2, unavailable GPU/resources, mismatched metadata or failed selection. Fix with documented reason; do not fabricate fallback. If GPU unavailable, finish code and notebook, mark G4 BLOCKED (full training), G5–G8 final blocked while draft work can proceed. Optional tasks: Streamlit, Grad-CAM, extra seeds, external test; not blockers to minimum PDF unless specifically requested later.
