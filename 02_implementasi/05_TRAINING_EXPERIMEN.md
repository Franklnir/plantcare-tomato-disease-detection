# Training, fine-tuning dan protokol eksperimen

## Config awal yang agent implementasikan
```yaml
seed: 42
image_size: [260, 260]
num_classes: 10
batch_size: 16
dataset:
  source: mohanty/PlantVillage
  revision: null  # isi commit aktual sebelum run final
  variant: color
  crop: Tomato
  validation_fraction_of_official_train: 0.20
  preserve_official_test: true
training:
  optimizer: adam
  loss: sparse_categorical_crossentropy
  selection_metric: val_macro_f1
  tie_breaker: val_loss
  patience: 5
  min_delta: 0.0
  dropout: 0.3
  class_weight: none
  custom_cnn: {epochs: 30, learning_rate: 0.001}
  b2_head: {epochs: 10, learning_rate: 0.001}
  b2_finetune: {epochs: 20, learning_rate: 0.00001, unfreeze_last_layers: 30}
```
Ini titik awal, bukan konfigurasi optimum. Simpan config lengkap termasuk preprocessing, augmentation, label mapping, runtime, hash manifest, dan versi dependensi. Validasi schema, fail bila revision null saat run final. Jangan gunakan test untuk tuning. Jika perubahan batch/LR/epoch dibuat setelah melihat validation, buat run baru dan catat alasannya.

## Matriks eksperimen minimum
| Run | Inisialisasi | Pelatihan | Maks epoch |
|---|---|---|---:|
| A | Random | Custom CNN semua layer | 30 |
| B1 | ImageNet | B2 frozen + train head | 10 |
| B2 | B1 best checkpoint | Fine-tune layer akhir | 20 |

B1/B2 adalah fase model utama, bukan klaim tiga model terpisah. Kandidat B dipilih dari checkpoint validasi B1/B2 terbaik. Eksperimen utama membandingkan A dan B. Untuk keadilan, input, split, seed, kebijakan augmentasi, definisi metrik dan perangkat sama bila mungkin. Anggaran epoch maksimum masing-masing 30; actual epoch, parameter trainable dan resource dicatat. Tidak menyimpulkan pretraining semata penyebab perbedaan karena arsitektur juga berbeda.

## Langkah eksekusi
1. Pastikan G1–G3 lulus, cek `nvidia-smi`, konfigurasi, manifest checksum dan mapping.
2. Smoke test dengan fixture/sampel train kecil terpisah: forward pass, 1–2 batch fit, validasi, save/load. Pastikan tidak ada NaN/Inf, bentuk output `[N,10]`, gradient berjalan. Jangan gunakan smoke artifacts sebagai hasil final.
3. Train A; callback validation macro-F1 per epoch menghitung argmax dari seluruh validation set (bukan rata-rata F1 per batch); log validation loss/accuracy. Callback F1 harus berjalan sebelum checkpoint dan early stopping. Jika metric callback gagal, stop; jangan mengganti metrik diam-diam.
4. Simpan checkpoint best per run berdasarkan lexicographic (macro-F1 maksimum, loss minimum untuk nilai sama); simpan checkpoint last terpisah untuk recovery. Early stopping berdasarkan validation macro-F1; catat epoch aktual. Simpan history dan durasi wall-clock. Hindari menimpa checkpoint antar fase.
5. Train B1 dengan base frozen, head baru. Pastikan pretrained weights ImageNet benar-benar tersedia. Jika unduhan gagal, jangan beralih weights=None untuk B; perbaiki koneksi atau BLOCKED.
6. Muat B1 best, unfreeze sesuai spesifikasi, compile ulang Adam LR 1e-5. Pastikan BN tidak berubah; train B2. Simpan trainable count/nama layer.
7. Pilih checkpoint A terbaik dan kandidat B terbaik dengan validation saja. Pilih model demo menurut macro-F1 validation, tie-break val loss; simpan `selection.json` locked sebelum membuka test.
8. Uji final kedua model di test dengan urutan sampel yang sama. Jangan mengulang tuning berdasarkan hasil test. Jika kesalahan kode ditemukan setelah test, dokumentasikan invalidasi dan koreksi; jangan mengklaim test tetap benar-benar unseen untuk keputusan baru.

## Logging
`history.csv`: run_id, phase, epoch, loss, accuracy, val_loss, val_accuracy, val_macro_f1, lr, epoch_seconds. Log waktu start/end, device, parameter count, checkpoint, reason stop. Simpan hasil meski akurasi rendah. Buat `run_index.csv` berisi run IDs, seed, config hash, manifest hash, status, failure reason, best epoch.

## Opsional
Ulang seed 7/42/123 dengan split tetap dan laporkan rata-rata ± SD secara jujur (jika hanya satu seed, jangan klaim stabilitas statistik). Tuning terbatas hanya pada validation, mis. dropout 0.2/0.3 atau LR. Catat semua run yang dilakukan, termasuk gagal. Jangan mengejar angka tertentu dengan memodifikasi test.
