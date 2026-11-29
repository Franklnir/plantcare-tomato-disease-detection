# Arsitektur dua model

## Alur sistem (diagram konseptual)
```mermaid
flowchart TD
 A[Dataset PlantVillage RGB] --> B[Audit label kualitas dan grup daun]
 B --> C{Audit data lulus?}
 C -- Tidak --> D[Karantina atau perbaiki data]
 D --> B
 C -- Ya --> E[Split train validation test berdasarkan grup]
 E --> F[Preprocessing konsisten]
 F --> G[Custom CNN from scratch]
 F --> H[EfficientNetV2B2 pretrained]
 G --> I[Training dan validasi]
 H --> I
 I --> J[Seleksi checkpoint berdasarkan validation]
 J --> K[Test terkunci dan evaluasi]
 K --> L[Ekspor model dan demonstrasi]
```
Diagram akhir dibuat ulang oleh kelompok dan diberi label bahwa preprocessing test/inferensi tidak mengandung augmentasi.

## Model A — Custom CNN
Input 260×260×3 float32, training-only augmentation, Rescaling 1/255. Tiga blok Conv2D (32,64,128 filter, kernel 3×3, padding same, use_bias=False) + BatchNormalization + ReLU + MaxPooling2D(2). Tambahkan GlobalAveragePooling2D, Dense(128, relu), Dropout(0.3), Dense(10, softmax, dtype=float32). Inisialisasi He untuk convolution (atau Keras default jika didokumentasikan); semua bobot mulai acak. Bukan model yang sudah terlatih.

## Model B — EfficientNetV2B2
Input sama, augmentation lalu backbone EfficientNetV2B2(weights='imagenet', include_top=False, include_preprocessing=True, input_shape=(260,260,3)). Backbone mengandung stem conv, blok Fused-MBConv/MBConv, squeeze-excitation pada blok terkait, top convolution. Head: GAP, Dropout(0.3), Dense(10, softmax, dtype=float32). Jangan mencantumkan jumlah blok/neuron yang tidak diverifikasi; keluarkan `model.summary()` dan layer table aktual dari runtime.

```python
# Contoh kontrak arsitektur, agent harus integrasikan dan uji.
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

def build_b2(augment):
    inputs = keras.Input((260, 260, 3), dtype='float32')
    x = augment(inputs)
    base = keras.applications.EfficientNetV2B2(
        include_top=False, weights='imagenet',
        input_shape=(260, 260, 3), include_preprocessing=True)
    base.trainable = False
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(10, activation='softmax', dtype='float32')(x)
    return keras.Model(inputs, outputs, name='plantcare_b2'), base
```

Feature extraction: freeze backbone, latih head. Fine-tuning: muat checkpoint head terbaik, unfreeze bagian atas backbone (default 30 layer terakhir yang eligible, catat nama/count; bukan asumsi blok), tetap freeze BatchNormalization dan panggil base `training=False`. Compile ulang setelah perubahan trainable dengan optimizer baru dan LR rendah. Pilih checkpoint terbaik antara tahap head dan fine-tune dari validation macro-F1. Tidak menjamin fine-tuning meningkatkan skor.

## Loss dan output
SparseCategoricalCrossentropy(from_logits=False), label integer 0–9, output probabilitas 10 kelas dengan jumlah mendekati 1. Optimizer Adam. Laporkan trainable/nontrainable params tiap fase. Model output tidak memberi diagnosis pasti atau probabilitas risiko terkalibrasi.

## Bukti arsitektur
`model_summary.txt`, `layer_table.csv` (nama, tipe, output shape, parameter, trainable), diagram model A/B (PNG/SVG untuk laporan), config dan log pengecekan forward pass. Uji head dan perubahan trainable saat fine-tuning. Model referensi B2 42 MB berbeda dari bundle `.keras` final; ukur keduanya bila tersedia.
