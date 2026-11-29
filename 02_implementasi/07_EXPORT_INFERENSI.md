# Export model dan demonstrasi tanpa Streamlit

## Pilihan default
Tidak perlu website untuk memenuhi tugas. CLI + notebook inferensi sudah cukup selama dosen bisa melihat model benar-benar memprediksi. Streamlit menjadi opsi bila pengguna ingin UI.

## Release bundle
`models/release/` berisi `model.keras` (model demo terpilih berdasarkan validation), `class_names.json`, `metadata.json`, `model_card.md`, `checksums.sha256`. Simpan checkpoint A dan B terpisah atau tautan sah jika ukuran/lisensi mengizinkan. Jangan menyertakan data mentah secara default. Gunakan format `.keras`; model inference tidak membutuhkan download bobot ImageNet ulang jika bundle lengkap.

Metadata: architecture, run_id, checkpoint sha256, dataset revision, manifest hash, labels version, image_size=[260,260], color=RGB, input_range=[0,255], output=softmax, model_params, file_size_bytes, versions, validation selection, test metrics provenance, limitations. Model card menyebut domain tomat, closed-set, hasil aktual, dataset license dan batasan. Ekspor tanpa mengubah weights; bandingkan prediksi sebelum/sesudah reload pada batch fixture/test yang sudah dievaluasi dengan toleransi terdokumentasi (float32 default atol 1e-5, periksa argmax). Jangan mengklaim TFLite/ONNX bila belum diuji.

## CLI contract
```bash
python -m plantcare.cli predict --bundle models/release --image path/to/leaf.jpg --top-k 3
```
Agent mengimplementasikan output JSON atau readable yang dapat dipilih; default readable. Schema JSON:
```json
{
  "model_id": "<run_id>",
  "image": "<basename>",
  "predicted_class_id": 1,
  "predicted_label": "<label aktual>",
  "confidence": "<float aktual 0..1>",
  "top_k": [],
  "inference_ms": "<float aktual>",
  "disclaimer": "Prediksi closed-set, bukan diagnosis pasti."
}
```
Di atas ilustrasi schema saja; kode aktual memakai float, bukan string placeholder. Top-k terdiri dari `class_id,label,score`; urut menurun. Validasi top-k 1–10, file exists, extension dan format aktual JPG/JPEG/PNG, ukuran maksimum usulan 10 MB dan batas piksel 25 juta, PIL verify + reopen, RGB, resize sama dengan training. Tangani file korup, non-image, metadata mismatch, missing weights dengan pesan jelas dan exit nonzero. Jangan memaksa user untuk upload foto ke layanan eksternal; inference lokal.

## Notebook demo
Buat sel yang load bundle, pilih image lokal, panggil fungsi prediksi yang sama, tampilkan gambar + top-3 dan disclaimer. Uji contoh benar, salah (jika ada), dan foto baru; jangan memilih hanya contoh berhasil untuk menyimpulkan generalisasi.

## Cara pengguna menjalankan setelah agent selesai
1. Unduh repo dan bundle model, ekstrak di folder yang sama.
2. Buat venv, install versi dari README/lockfile yang telah diuji; `python -m pip install -e .`.
3. Jalankan perintah predict di atas dengan path foto nyata. CPU memadai untuk satu foto (ukur latency aktual).
4. Tidak perlu GPU atau training ulang untuk inference. Jika hanya model yang dibagikan, tetap butuh kode preprocessing/class map dan runtime kompatibel.
5. Jika error, baca log dan dokumen recovery; verifikasi checksum model, jangan men-download model lain secara diam-diam.

G6: reload parity lulus, prediksi satu citra benar-benar berjalan, file invalid ditolak, bundle dapat dibuka tanpa path absolut/rahasia.
