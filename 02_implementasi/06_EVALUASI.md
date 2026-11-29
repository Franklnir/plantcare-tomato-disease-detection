# Testing, evaluasi dan analisis ilmiah

## Protokol
Input: selection locked, dua checkpoint, manifest test immutable, class map, config. Load dengan `compile=False` bila perlu; verifikasi checksum dan input shape. Inferensi deterministic (training=False), tanpa augmentation. Prediksi sekali untuk setiap sampel, simpan y_true, y_pred, p0..p9, sample_id, run_id. Pastikan seluruh test diproses tepat satu kali, order cocok manifest, label valid, probabilitas finite dan jumlah ~1. Jangan menyaring sampel sulit atau salah prediksi.

## Metrik wajib
- Accuracy = jumlah benar / N.
- Precision kelas = TP/(TP+FP); recall kelas = TP/(TP+FN); F1 = 2PR/(P+R) jika denominator >0.
- Macro = rata-rata semua 10 kelas dengan bobot sama; weighted = bobot berdasarkan support. Laporkan keduanya beserta per-class metrics dan support. Jika denominator nol, gunakan `zero_division=0` dengan catatan, bukan menyembunyikan kelas.
- Confusion matrix 10×10 (baris true, kolom predicted); simpan count dan normalized by true row untuk interpretasi. Total count = N. Label axes jelas.

```python
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix, classification_report
labels = list(range(10))
acc = accuracy_score(y_true, y_pred)
p, r, f1, _ = precision_recall_fscore_support(y_true, y_pred, labels=labels, average='macro', zero_division=0)
cm = confusion_matrix(y_true, y_pred, labels=labels)
report = classification_report(y_true, y_pred, labels=labels, target_names=class_names, output_dict=True, zero_division=0)
assert cm.sum() == len(y_true)
```
Gunakan validation macro-F1 untuk seleksi, testing macro-F1 untuk laporan; keduanya jangan tercampur. Persentase dan angka desimal konsisten (mis. 0.92 = 92%).

## Grafik dan tabel
- Distribusi dataset per kelas/split; kurva train/val accuracy dan loss untuk A dan B (B1/B2 dengan pemisah fase); val macro-F1; confusion matrix count/normalized; bar macro metrics; contoh prediksi benar dan salah dengan confidence score.
- Tabel A vs B: accuracy, macro precision/recall/F1, weighted F1, test N, model params, model file bytes, train time total (B1+B2), inferensi latency. Jangan plot angka dummy.
- Latency tambahan: hardware sama, batch 1, input preloaded untuk model-only; warm-up 10, ukur minimal 50 forward pass dengan sinkronisasi/materialisasi `.numpy()`, median/p95, satuan ms. Pisahkan end-to-end (decode+resize+predict). Catat mode CPU/GPU dan precision. Hindari klaim hasil universal.

## Analisis hasil
Jawab model mana lebih baik pada metrik dan trade-off; bedakan hasil validasi dan test. Analisis minimal 3 pasangan kelas yang sering tertukar bila data mendukung, lihat sampel aktual dan jelaskan kemungkinan kemiripan gejala, cahaya, label noise, imbalance. Bila kesalahan sedikit, laporkan jumlah nyata. Bahas overfitting (gap kurva train-val, val loss memburuk), underfitting (keduanya rendah), keterbatasan satu seed bila berlaku. Tidak menyatakan hubungan kausal hanya dari visualisasi.

## Generalisasi
PlantVillage mayoritas citra kondisi terkontrol; hasil tidak otomatis berlaku di kebun. Opsional: dataset/foto eksternal berizin dengan label yang dapat diverifikasi dan sesuai 10 kelas; jangan gabungkan ke test inti atau gunakan untuk tuning setelah hasil eksternal dilihat. Laporkan sumber, N, mapping, metrik terpisah. Jika foto tidak berlabel, hanya demo kualitatif, bukan akurasi. Model closed-set tetap memprediksi salah satu kelas; confidence bukan deteksi OOD atau kepastian diagnosis.

## Artefak G5
`results/final/selection.json`, `comparison.csv`, `metrics.json`, `per_class.csv` per model, `predictions.csv`, confusion matrices, `figures/`, `analysis.md`, `evaluation_protocol.md`, checksum. Simpan log per-run; setiap angka laporan dapat ditelusuri ke artefak. G5 gagal jika N test tidak cocok, metric palsu, class map salah atau selection tidak locked.
