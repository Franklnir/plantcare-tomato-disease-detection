# Kontribusi anggota, etika dan penggunaan AI

PDF dosen mengizinkan AI generatif sebagai alat bantu dengan verifikasi, tetapi melarang menyerahkan keluaran AI mentah sebagai karya sendiri. Agent boleh membantu membuat kode, menjalankan pipeline, membuat diagram, draft laporan dan slide. Mahasiswa harus memeriksa hasil, melakukan review, memahami proses serta mengakui penggunaan AI. Jangan mengklaim seluruh pekerjaan hasil manual jika tidak demikian. Setiap anggota dapat diminta melakukan demo atau menjawab secara individu.

## Pembagian kerja (acuan empat anggota, belum diisi)
| Anggota | Nama/NIM | Tugas sesuai PDF | Bukti nyata |
|---|---|---|---|
| 1 | [konfirmasi] | Koordinator, pendahuluan, masalah, literatur | review sumber, scope, catatan revisi |
| 2 | [konfirmasi] | Dataset, lisensi, label, preprocessing, distribusi | audit manifest, review sampel |
| 3 | [konfirmasi] | Arsitektur, implementasi, training, tuning | run log, config review, penjelasan model |
| 4 | [konfirmasi] | Testing, evaluasi, visualisasi, integrasi, demo | metrik audit, demo rehearsal |
| Semua | aktual | Integrasi, validasi, kesimpulan, pustaka, orisinalitas, presentasi | persetujuan final dan catatan Q&A |

Jumlah anggota aktual ditetapkan dosen; sesuaikan proporsional dengan persetujuan jika bukan 4. Agent tidak boleh mengisi identitas dari tebakan atau membuat commit/bukti palsu atas nama anggota. Nama/NIM hanya untuk laporan akademik; jangan taruh pada repositori publik tanpa izin.

## Log bantuan AI
`docs/ai_usage.md` memuat tanggal, tool/model bila diketahui, tujuan bantuan, file/artefak yang dibuat, pemeriksa manusia, verifikasi (test/rujukan), revisi dan keputusan akhir. Contoh format kosong:

| Tanggal | AI/tool | Bantuan | Verifikasi | Pemeriksa | Keputusan |
|---|---|---|---|---|---|
| [aktual] | [aktual] | [aktual] | [aktual] | [aktual] | [aktual] |

Usulan pernyataan laporan (sesuaikan fakta): “AI generatif digunakan untuk membantu perancangan struktur proyek, pengembangan kode, dokumentasi, dan penyuntingan naskah. Kelompok memeriksa sumber, meninjau kode, menjalankan atau memverifikasi eksperimen, serta bertanggung jawab atas hasil dan interpretasi yang dilaporkan.” Jangan gunakan jika tidak mencerminkan pekerjaan nyata.

## Review manusia wajib
- Setujui ruang lingkup, sumber dan lisensi; periksa sample data dan split audit.
- Jalankan/observasi training dan simpan bukti aktual; pahami freeze/unfreeze, loss, epoch dan metrik.
- Periksa hasil/angka laporan terhadap JSON/CSV; baca seluruh laporan dan revisi isi.
- Latihan demo dan tanya jawab individu. Konfirmasi kontribusi dan aturan pengumpulan.

## Etika penggunaan model
Gunakan sumber berlisensi, atribusi dataset/pretrained model/framework/kode. Hindari data pribadi di foto atau repo. Jangan membuat rekomendasi pestisida/diagnosis definitif dari model. Laporkan keterbatasan, bias latar, imbalance, hasil rendah dan kesalahan. Jangan manipulasi grafik/metrik atau memasukkan test ke training. Tidak ada pengumpulan otomatis tanpa pemeriksaan pengguna.
