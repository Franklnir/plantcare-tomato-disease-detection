# Environment, Google Colab dan eksekusi

## Setup
Gunakan Python versi yang kompatibel dengan TensorFlow yang benar-benar terpasang (target praktis 3.10–3.12 bila didukung runtime). Gunakan `tf.keras` konsisten; jangan campur Keras 2/3 tanpa pengujian. Dependensi inti: tensorflow, numpy, pandas, scikit-learn, Pillow, matplotlib, seaborn (opsional), PyYAML, datasets, huggingface_hub, pytest; Streamlit ekstra opsional. Pin versi yang telah lolos smoke test dan simpan lockfile/environment; jangan mengganti paket GPU bawaan Colab secara membabi buta. Jangan instal driver CUDA manual di Colab.

## Pemeriksaan awal
```python
import sys, platform, tensorflow as tf
print(sys.version, platform.platform(), tf.__version__)
print(tf.config.list_physical_devices('GPU'))
```
```bash
nvidia-smi
python -m pip check
```
Jika GPU kosong, jangan menyatakan training GPU. CPU smoke test boleh; full training B2 sebaiknya GPU. Catat GPU dan VRAM aktual, bukan asumsi T4. Seed 42 untuk Python/NumPy/TF; aktifkan determinism jika kompatibel dan catat bila tidak. Mixed precision opsional pada GPU yang sesuai, output Softmax float32. Uji stabilitas loss terlebih dahulu.

## Notebook `01_colab_pipeline.ipynb`
Agent membuat notebook yang runnable dari atas ke bawah, dengan sel markdown tujuan dan sel Python/shell yang memanggil modul CLI yang sama. Tidak menduplikasi logika training. Urutan:
1. Instruksi Runtime > Change runtime type > GPU; buka https://colab.research.google.com/.
2. Dapatkan repo (upload ZIP/clone repo yang benar-benar tersedia; jangan gunakan URL palsu). Atur `PROJECT_ROOT`, verifikasi file.
3. Opsional mount Drive dengan persetujuan pengguna: `from google.colab import drive; drive.mount('/content/drive')`. Tetapkan folder hasil milik pengguna; jangan membaca Drive lain.
4. Instal dependensi yang dibutuhkan; verifikasi versi/GPU/ruang disk. Restart runtime jika diperlukan, ulangi sel setup.
5. Unduh data, EDA, split, audit. Cache data pada disk runtime lokal `/content`, bukan membaca ribuan file langsung dari Drive.
6. Smoke test, train baseline, train B2 head dan fine-tune, checkpoint berkala.
7. Select berdasarkan validation, evaluate sekali setelah lock; ekspor hasil.
8. Salin bundle hasil, log, config dan manifest ke lokasi Drive yang dipilih atau download ZIP. Verifikasi checksum dan daftar file.

## Recovery dan resource
- Google Colab free tidak menjamin GPU atau durasi. Jangan menjalankan UI Streamlit pada Colab sebagai server publik; jalankan demo di PC lokal.
- OOM: catat error dan run ID; kurangi batch 16→8→4, kurangi cache RAM, gunakan prefetch, restart runtime jika perlu. Bila perubahan memengaruhi fairness, terapkan kebijakan batch sama pada kedua model atau jelaskan perbedaan.
- Jika runtime terputus, simpan checkpoint per epoch dan state epoch/phase/best score. Validasi hash manifest dan config sebelum resume. Catat jika optimizer/RNG state tidak dapat dipulihkan persis; jangan klaim resume deterministik.
- Jangan menurunkan resolusi atau mengganti model diam-diam. Jika 260 tidak feasible, ajukan 224 untuk keduanya dan buat run baru dengan alasan.
- Estimasi waktu dari 1 epoch aktual (durasi × sisa epoch); bukan janji. Monitor storage dan sisakan ruang untuk checkpoint. Simpan data/artefak sesuai lisensi.

## Jalur lokal
Windows PowerShell: `py -m venv .venv`, `.\.venv\Scripts\Activate.ps1`, `python -m pip install -e .`. Linux/macOS: `python3 -m venv .venv`, `source .venv/bin/activate`, install. Jika GPU lokal tidak tersedia, gunakan CPU untuk CLI/demo dan Colab untuk training. Agent harus menguji instalasi bersih sesuai OS yang tersedia, laporkan OS yang belum diuji.
