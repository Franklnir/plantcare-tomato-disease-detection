# Referensi awal yang dapat diverifikasi

Dosen mensyaratkan minimal 8 sumber relevan (jurnal/prosiding, buku akademik, dokumentasi resmi, dataset resmi). Berikut daftar calon sumber primer/teknis; agent harus membuka, memeriksa metadata penulis/tahun/DOI dan menyesuaikan sitasi dengan isi aktual. Jangan mengarang DOI, author atau halaman. Gunakan sumber yang benar-benar dikutip, bukan sekadar padding. Gaya IEEE adalah usulan; urutkan berdasarkan kemunculan dalam laporan final.

1. Mohanty, S. P., Hughes, D. P., & Salathé, M. (2016). Using Deep Learning for Image-Based Plant Disease Detection. *Frontiers in Plant Science*, 7, 1419. https://doi.org/10.3389/fpls.2016.01419 — konteks PlantVillage dan batas generalisasi.
2. Tan, M., & Le, Q. (2021). EfficientNetV2: Smaller Models and Faster Training. *Proceedings of ICML*, PMLR 139, 10096–10106. https://proceedings.mlr.press/v139/tan21a.html — arsitektur dan efisiensi.
3. Assessing the performance of domain-specific models for plant leaf disease classification: a comprehensive benchmark of transfer-learning on open datasets (2025). *Scientific Reports*. https://doi.org/10.1038/s41598-025-03235-w ; https://pmc.ncbi.nlm.nih.gov/articles/PMC12125250/ — benchmark lintas dataset; lengkapi metadata penulis dari artikel.
4. PlantVillage Dataset, repositori resmi. https://github.com/spMohanty/PlantVillage-Dataset — struktur data, grup daun dan sitasi.
5. Mohanty/PlantVillage, Hugging Face dataset card. https://huggingface.co/datasets/mohanty/PlantVillage — varian RGB, split, schema dan lisensi (CC BY-SA 3.0 tercantum di card; verifikasi revisi).
6. Keras Applications. https://keras.io/api/applications/ — ukuran B2 42 MB, parameter 10,2 M, ImageNet 80,5%.
7. Keras EfficientNetV2 models. https://keras.io/api/applications/efficientnet_v2/efficientnet_v2_models/ — API, preprocessing internal, pretrained weights.
8. Keras Transfer learning & fine-tuning. https://keras.io/guides/transfer_learning/ — freeze, recompile, BatchNormalization dan low learning rate.
9. Scikit-learn model evaluation. https://scikit-learn.org/stable/modules/model_evaluation.html — definisi metrik, macro/weighted dan confusion matrix; verifikasi versi.
10. Scikit-learn StratifiedGroupKFold. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html — split grup dan stratifikasi.
11. Google Colab FAQ. https://research.google.com/colaboratory/faq.html — batas resource dan GPU.
12. TensorFlow tf.data performance guide. https://www.tensorflow.org/guide/data_performance — pipeline, cache dan prefetch.
13. Streamlit file uploader. https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader — hanya jika opsi UI digunakan.

## Perkuat studi literatur
Tambahkan 2–4 artikel ilmiah primer tentang klasifikasi penyakit daun (CNN/transfer learning, tomato, domain shift), terutama jika dosen mengutamakan jurnal. Verifikasi venue, DOI dan hasil di artikel asli, bukan ringkasan AI. Jangan menyamakan benchmark ImageNet dengan hasil PlantVillage. Tabel literatur disarankan: sumber, dataset, pendekatan, metrik yang benar-benar dilaporkan, keterbatasan, relevansi project. Jangan membandingkan angka secara langsung jika split/dataset berbeda tanpa kualifikasi.

## Sumber internal
`Project_Kecerdasan_Buatan_TIF701.pdf` — instruksi tugas, 6 halaman, bukan artikel ilmiah; catat sebagai acuan ketentuan, jangan menghitungnya sebagai pengganti 8 sumber penelitian/teknis. Seluruh tautan di atas merupakan titik awal; cek akses dan tanggal sebelum finalisasi.
