# Struktur repositori implementasi dan kontrak perintah

Agent membangun repositori berikut, bukan memindahkan seluruh dataset ke Git. Blueprint boleh disalin ke `specs/`.

```text
PlantCare-AI/
  README.md
  AGENTS.md
  .gitignore
  pyproject.toml
  requirements.txt
  requirements-lock.txt
  configs/experiment.yaml
  configs/class_names.json
  src/plantcare/
    __init__.py
    cli.py
    config.py
    dataset.py
    split.py
    preprocess.py
    models.py
    train.py
    evaluate.py
    inference.py
    export.py
    audit.py
  notebooks/01_colab_pipeline.ipynb
  tests/
    test_dataset.py
    test_split.py
    test_preprocess.py
    test_models.py
    test_inference.py
    test_metrics.py
    test_cli.py
  data/
    README.md
    raw/                  # ignored
    manifests/all.csv
    manifests/train.csv
    manifests/val.csv
    manifests/test.csv
    audit/
  runs/<run_id>/
    config.yaml
    environment.json
    history.csv
    checkpoints/
    model_summary.txt
    metrics.json
    per_class.csv
    predictions.csv
    figures/
    logs/
  models/release/         # external bundle if large
  results/final/
  demo/app.py             # optional Streamlit
  docs/
    scope.md
    decisions.md
    dataset_card.md
    model_card.md
    ai_usage.md
    contributions.md
    status.md
    commands.md
    diagrams/
    references.md
  submission/
    laporan.pdf
    presentasi.pptx
    manifest.json
  reference/              # PDF dosen, private
```

## CLI yang harus diimplementasikan
Perintah di bawah adalah kontrak target, belum runnable sampai agent menulis kode. Semua path relatif terhadap root atau `--root`, tidak hardcoded Drive/local username. Exit 0 hanya untuk sukses, nonzero untuk error; `--help` tersedia.

```bash
python -m pip install -e .
python -m plantcare.cli env --config configs/experiment.yaml
python -m plantcare.cli prepare --config configs/experiment.yaml
python -m plantcare.cli audit-data --config configs/experiment.yaml
python -m plantcare.cli split --config configs/experiment.yaml
python -m plantcare.cli audit-split --config configs/experiment.yaml
python -m plantcare.cli smoke --config configs/experiment.yaml
python -m plantcare.cli train --config configs/experiment.yaml --model custom_cnn
python -m plantcare.cli train --config configs/experiment.yaml --model efficientnetv2b2
python -m plantcare.cli select --config configs/experiment.yaml
python -m plantcare.cli evaluate --config configs/experiment.yaml --selection results/final/selection.json
python -m plantcare.cli export --selection results/final/selection.json --out models/release
python -m plantcare.cli predict --bundle models/release --image sample.jpg --top-k 3
python -m pytest -q
```

`train` menerima `--resume RUN_ID` dengan validasi config/hash; `smoke` memakai fixture terpisah, tidak menghasilkan artefak final. `select` membaca hanya validasi; `evaluate` menolak selection belum terkunci. `export` memilih model demo berdasarkan validation selection dan menyimpan dua checkpoint final secara terpisah jika memungkinkan. Buat `--dry-run` untuk persiapan yang membutuhkan jaringan, dan `--data-dir`/config override yang terdokumentasi. Jangan menambahkan flag yang tidak diimplementasikan ke README aktual.

## Kontrak artefak
- Manifest CSV: `sample_id,relative_path,label_name,label_id,leaf_id,group_id,sha256,official_split,split,width,height`.
- Config YAML satu sumber kebenaran; salin immutable ke setiap run. Class map JSON berurutan ID 0–9.
- Run ID unik mis. timestamp UTC + model + seed; tidak overwrite hasil lama.
- `environment.json` memuat versi Python/TF/Keras/CUDA terlihat, GPU, OS, seed, git commit (jika ada), config dan manifest SHA256.
- `selection.json`: model, run_id, checkpoint, validation macro-F1/loss, aturan seleksi, hash manifest, timestamp dan status locked.
- Model release: `.keras`, class map, model card, metadata.json, checksums.sha256. Tidak ada credentials.
