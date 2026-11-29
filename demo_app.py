"""
PlantCare-AI Interactive Web Demo
Mata Kuliah: TIF701 Kecerdasan Buatan (Gasal 2026/2027)
Kelompok: 1 — Dosen Pengampu: Donny Maulana, S.Kom., M.M.S.I.

Menjalankan server web lokal mandiri untuk demonstrasi interaktif model EfficientNetV2B2.
Tidak memerlukan Streamlit; berjalan langsung via Python standard library + TensorFlow.
"""

import os
import sys
import json
import time
import base64
import webbrowser
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
import numpy as np
from PIL import Image

# Tambahkan src ke sys.path
BASE_DIR = Path(__file__).resolve().parent
PLANTCARE_DIR = BASE_DIR / "PlantCare-AI"
if (PLANTCARE_DIR / "src").exists():
    sys.path.insert(0, str(PLANTCARE_DIR / "src"))
elif (BASE_DIR / "src").exists():
    sys.path.insert(0, str(BASE_DIR / "src"))

from plantcare.inference import PlantCarePredictor

# Cari release bundle
BUNDLE_PATHS = [
    PLANTCARE_DIR / "models" / "release",
    BASE_DIR / "submission",
    BASE_DIR / "models" / "release"
]
BUNDLE_PATH = None
for bp in BUNDLE_PATHS:
    if (bp / "model.keras").exists():
        BUNDLE_PATH = bp
        break

if not BUNDLE_PATH:
    raise FileNotFoundError("Model rilis model.keras tidak ditemukan di direktori submission atau models/release!")

print(f"[INIT] Memuat model Keras v3 dari {BUNDLE_PATH}...")
predictor = PlantCarePredictor(bundle_dir=BUNDLE_PATH)
print("[OK] Model EfficientNetV2B2 siap untuk demonstrasi inferensi.")

# Deskripsi dan rekomendasi penyakit daun tomat
DISEASE_INFO = {
    "Tomato___Bacterial_spot": {
        "nama": "Bercak Bakteri (Bacterial Spot)",
        "patogen": "Xanthomonas perforans / euvesicatoria",
        "gejala": "Bercak kecil kehitaman berair pada daun muda, terkadang memiliki halo kekuningan di tepi lesi.",
        "rekomendasi": "Semprot bakterisida berbasis tembaga (copper hydroxide), hindari penyiraman overhead, dan rotasi tanaman."
    },
    "Tomato___Early_blight": {
        "nama": "Hawar Daun Awal (Early Blight)",
        "patogen": "Alternaria solani",
        "gejala": "Bercak cokelat melingkar konsentris seperti papan sasaran tembak pada daun tua bagian bawah.",
        "rekomendasi": "Pangkas daun bawah yang terinfeksi, aplikasikan fungisida klorotalonil/mankozeb, dan gunakan mulsa plastik."
    },
    "Tomato___Late_blight": {
        "nama": "Hawar Daun Akhir (Late Blight)",
        "patogen": "Phytophthora infestans",
        "gejala": "Bercak basah besar kelabu-kehijauan meluas cepat, lapisan kapang putih di bawah daun pada cuaca lembap.",
        "rekomendasi": "Segera musnahkan tanaman sakit berat, aplikasikan fungisida sistemik metalaksil/simoksanil, jaga sirkulasi udara."
    },
    "Tomato___Leaf_Mold": {
        "nama": "Kapang Daun (Leaf Mold)",
        "patogen": "Passalora fulva (Cladosporium)",
        "gejala": "Bercak pucat kekuningan di permukaan atas daun, tertutup masa spora beludru zaitun/cokelat di permukaan bawah.",
        "rekomendasi": "Kurangi kelembapan greenhouse di bawah 85%, tingkatkan ventilasi, dan aplikasikan fungisida protektif."
    },
    "Tomato___Septoria_leaf_spot": {
        "nama": "Bercak Daun Septoria (Septoria Leaf Spot)",
        "patogen": "Septoria lycopersici",
        "gejala": "Bercak bulat kecil berlimpah dengan pusat kelabu terang dan tepi cokelat gelap disertai bintik hitam piknidia.",
        "rekomendasi": "Singkirkan sisa tanaman terinfeksi, jaga jarak tanam, dan lakukan fungisida protektif berkala."
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "nama": "Tungau Laba-laba Dua Bintik (Spider Mites)",
        "patogen": "Tetranychus urticae",
        "gejala": "Bintik-bintik klorotik putih/kuning di permukaan daun, jaring halus tipis di balik daun pada populasi padat.",
        "rekomendasi": "Aplikasikan akarisida selektif (abamektin) atau minyak nimba, basahi daun secara berkala untuk menekan tungau."
    },
    "Tomato___Target_Spot": {
        "nama": "Bercak Sasaran (Target Spot)",
        "patogen": "Corynespora cassiicola",
        "gejala": "Bercak nekrotik cokelat melingkar dengan cincin konsentris mirip hawar awal tetapi menyerang seluruh kanopi.",
        "rekomendasi": "Hindari kelembapan kanopi yang berkepanjangan dan semprotkan fungisida azoksistrobin atau difenokonazol."
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "nama": "Virus Daun Keriting Kuning Tomat (TYLCV)",
        "patogen": "Begomovirus (Ditularkan Kutu Kebul / Bemisia tabaci)",
        "gejala": "Tepi daun melengkung ke atas, menguning di sela tulang daun, tanaman kerdil, dan bunga gugur sebelum berbuah.",
        "rekomendasi": "Kendalikan vektor kutu kebul dengan insektisida imidacloprid / perangkap kuning, gunakan varietas tahan."
    },
    "Tomato___Tomato_mosaic_virus": {
        "nama": "Virus Mosaik Tomat (ToMV)",
        "patogen": "Tobamovirus (Tular Benih & Mekanis)",
        "gejala": "Motif mosaik belang hijau tua dan hijau muda tidak teratur pada helai daun, daun menyempit seperti tali sepatu.",
        "rekomendasi": "Sterilisasi alat potong dengan trisodium fosfat, cabut dan bakar tanaman terinfeksi, cuci tangan sebelum merawat."
    },
    "Tomato___healthy": {
        "nama": "Daun Sehat (Healthy Leaf)",
        "patogen": "Tidak Ada (Kondisi Optimal)",
        "gejala": "Warna hijau merata, permukaan daun mulus tanpa bercak nekrotik, klorosis, maupun deformasi bentuk.",
        "rekomendasi": "Pertahankan penyiraman teratur, pemupukan NPK seimbang, dan sanitasi kebun preventif."
    }
}

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>PlantCare-AI — Demonstrasi Interaktif</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
  <style>
    :root {
      --primary: #1e3a8a;
      --primary-light: #3b82f6;
      --secondary: #10b981;
      --accent: #f59e0b;
      --bg: #f8fafc;
      --card: #ffffff;
      --text: #0f172a;
      --text-muted: #64748b;
      --border: #e2e8f0;
      --shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05), 0 8px 10px -6px rgba(0, 0, 0, 0.03);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Plus Jakarta Sans', sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.6;
      padding: 30px 20px;
    }
    .container {
      max-width: 1050px;
      margin: 0 auto;
    }
    header {
      background: linear-gradient(135deg, #1e3a8a 0%, #047857 100%);
      color: white;
      padding: 30px 35px;
      border-radius: 20px;
      box-shadow: 0 15px 35px -10px rgba(30, 58, 138, 0.3);
      margin-bottom: 30px;
    }
    .badge {
      display: inline-block;
      background: rgba(255, 255, 255, 0.2);
      backdrop-filter: blur(8px);
      padding: 6px 14px;
      border-radius: 30px;
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 0.5px;
      margin-bottom: 12px;
    }
    header h1 {
      font-size: 28px;
      font-weight: 800;
      margin-bottom: 8px;
    }
    header p {
      font-size: 15px;
      opacity: 0.9;
    }
    .grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 25px;
    }
    @media(max-width: 820px) { .grid { grid-template-columns: 1fr; } }
    .card {
      background: var(--card);
      border-radius: 18px;
      border: 1px solid var(--border);
      padding: 26px;
      box-shadow: var(--shadow);
    }
    .card h2 {
      font-size: 19px;
      font-weight: 700;
      margin-bottom: 18px;
      display: flex;
      align-items: center;
      gap: 10px;
      color: var(--primary);
    }
    .drop-zone {
      border: 2px dashed #cbd5e1;
      border-radius: 14px;
      padding: 30px 20px;
      text-align: center;
      cursor: pointer;
      transition: all 0.2s ease;
      background: #f8fafc;
    }
    .drop-zone:hover {
      border-color: var(--primary-light);
      background: #eff6ff;
    }
    .drop-zone svg {
      width: 48px;
      height: 48px;
      color: var(--text-muted);
      margin-bottom: 10px;
    }
    .preview-box {
      width: 100%;
      height: 240px;
      border-radius: 12px;
      overflow: hidden;
      display: none;
      background: #000;
      margin-top: 15px;
      position: relative;
    }
    .preview-box img {
      width: 100%;
      height: 100%;
      object-fit: contain;
    }
    .samples-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 10px;
      margin-top: 15px;
    }
    .sample-btn {
      background: #f1f5f9;
      border: 1px solid var(--border);
      padding: 8px;
      border-radius: 10px;
      cursor: pointer;
      font-size: 12px;
      font-weight: 600;
      text-align: center;
      transition: all 0.15s;
    }
    .sample-btn:hover {
      background: #e2e8f0;
      border-color: var(--primary-light);
      color: var(--primary);
    }
    .btn-predict {
      width: 100%;
      background: var(--secondary);
      color: white;
      border: none;
      padding: 14px;
      border-radius: 12px;
      font-size: 16px;
      font-weight: 700;
      cursor: pointer;
      margin-top: 18px;
      box-shadow: 0 4px 14px rgba(16, 185, 129, 0.3);
      transition: all 0.2s;
    }
    .btn-predict:hover {
      background: #059669;
      transform: translateY(-1px);
    }
    .btn-predict:disabled {
      background: #94a3b8;
      cursor: not-allowed;
      box-shadow: none;
    }
    .result-container {
      display: none;
    }
    .res-badge {
      background: #ecfdf5;
      color: #065f46;
      border: 1px solid #a7f3d0;
      padding: 6px 12px;
      border-radius: 20px;
      font-size: 13px;
      font-weight: 700;
      display: inline-block;
      margin-bottom: 12px;
    }
    .res-badge.danger {
      background: #fef2f2;
      color: #991b1b;
      border-color: #fecaca;
    }
    .res-title {
      font-size: 22px;
      font-weight: 800;
      color: var(--text);
      margin-bottom: 4px;
    }
    .res-pathogen {
      font-size: 13px;
      color: var(--text-muted);
      font-style: italic;
      margin-bottom: 18px;
    }
    .metric-row {
      display: flex;
      justify-content: space-between;
      padding: 10px 14px;
      background: #f8fafc;
      border-radius: 10px;
      margin-bottom: 15px;
      font-family: 'JetBrains Mono', monospace;
      font-size: 13px;
    }
    .prob-bar {
      margin-bottom: 12px;
    }
    .prob-header {
      display: flex;
      justify-content: space-between;
      font-size: 13px;
      font-weight: 600;
      margin-bottom: 4px;
    }
    .bar-bg {
      height: 10px;
      background: #e2e8f0;
      border-radius: 5px;
      overflow: hidden;
    }
    .bar-fill {
      height: 100%;
      background: linear-gradient(90deg, #3b82f6, #10b981);
      border-radius: 5px;
      width: 0%;
      transition: width 0.6s ease;
    }
    .advice-box {
      margin-top: 18px;
      padding: 14px;
      background: #fefce8;
      border: 1px solid #fef08a;
      border-radius: 12px;
      font-size: 13px;
    }
    .advice-box h4 {
      color: #854d0e;
      margin-bottom: 6px;
      font-weight: 700;
    }
    .empty-placeholder {
      text-align: center;
      padding: 60px 20px;
      color: var(--text-muted);
    }
    .empty-placeholder svg {
      width: 56px;
      height: 56px;
      color: #cbd5e1;
      margin-bottom: 12px;
    }
    footer {
      text-align: center;
      margin-top: 35px;
      font-size: 13px;
      color: var(--text-muted);
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="badge">TIF701 KECERDASAN BUATAN — GASAL 2026/2027</div>
      <h1>PlantCare-AI: Demonstrasi Klasifikasi Penyakit Daun Tomat</h1>
      <p>Model Rilis: <strong>EfficientNetV2B2 Transfer Learning</strong> | Dosen: Donny Maulana, S.Kom., M.M.S.I.</p>
    </header>

    <div class="grid">
      <!-- PANEL KIRI: INPUT GAMBAR -->
      <div class="card">
        <h2>
          <svg width="22" height="22" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"></path></svg>
          Input Citra Daun Tomat
        </h2>

        <div class="drop-zone" id="dropZone" onclick="document.getElementById('fileInput').click()">
          <svg fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"></path></svg>
          <p style="font-weight: 600; font-size: 14px;">Klik untuk unggah atau seret citra daun</p>
          <p style="font-size: 12px; color: var(--text-muted); margin-top: 4px;">Mendukung format JPG, JPEG, PNG (Maks 10MB)</p>
          <input type="file" id="fileInput" accept="image/*" style="display: none;" onchange="handleFileSelect(event)">
        </div>

        <div class="preview-box" id="previewBox">
          <img id="previewImg" src="" alt="Pratinjau Citra">
        </div>

        <p style="font-size: 13px; font-weight: 700; margin-top: 18px; color: var(--text);">Atau Uji Cepat Menggunakan 10 Sampel Asli PlantVillage:</p>
        <div class="samples-grid">
          <button class="sample-btn" onclick="loadSample('daun_sehat.jpg')">Daun Sehat</button>
          <button class="sample-btn" onclick="loadSample('bercak_bakteri.jpg')">Bercak Bakteri</button>
          <button class="sample-btn" onclick="loadSample('hawar_awal.jpg')">Hawar Awal</button>
          <button class="sample-btn" onclick="loadSample('hawar_akhir.jpg')">Hawar Akhir</button>
          <button class="sample-btn" onclick="loadSample('kapang_daun.jpg')">Kapang Daun</button>
          <button class="sample-btn" onclick="loadSample('bercak_septoria.jpg')">Bercak Septoria</button>
          <button class="sample-btn" onclick="loadSample('tungau_laba_laba.jpg')">Tungau Laba-laba</button>
          <button class="sample-btn" onclick="loadSample('bercak_sasaran.jpg')">Bercak Sasaran</button>
          <button class="sample-btn" onclick="loadSample('virus_kuning_keriting.jpg')">Virus Keriting</button>
          <button class="sample-btn" onclick="loadSample('virus_mosaik.jpg')">Virus Mosaik</button>
        </div>

        <button class="btn-predict" id="predictBtn" onclick="runPrediction()" disabled>Jalankan Prediksi AI</button>
      </div>

      <!-- PANEL KANAN: HASIL PREDIKSI -->
      <div class="card">
        <h2>
          <svg width="22" height="22" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
          Hasil Diagnosis & Probabilitas
        </h2>

        <div class="empty-placeholder" id="placeholder">
          <svg fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"></path></svg>
          <p style="font-weight: 600;">Belum ada citra yang dianalisis</p>
          <p style="font-size: 13px; margin-top: 4px;">Pilih citra daun di sebelah kiri lalu klik "Jalankan Prediksi AI".</p>
        </div>

        <div class="result-container" id="resultContainer">
          <div id="statusBadge" class="res-badge">TERDIAGNOSIS</div>
          <div class="res-title" id="resTitle">-</div>
          <div class="res-pathogen" id="resPathogen">-</div>

          <div class="metric-row">
            <span>Tingkat Keyakinan (Top-1):</span>
            <strong id="resConfidence" style="color: var(--primary);">-</strong>
          </div>
          <div class="metric-row">
            <span>Latensi Inferensi CPU:</span>
            <strong id="resLatency">-</strong>
          </div>

          <h3 style="font-size: 14px; font-weight: 700; margin: 15px 0 10px;">Distribusi Probabilitas (Top-3):</h3>
          <div id="probBars"></div>

          <div class="advice-box" id="adviceBox">
            <h4 id="adviceTitle">Gejala & Rekomendasi Penanganan:</h4>
            <p id="adviceText" style="margin-bottom: 6px;"></p>
            <p id="adviceAction" style="font-weight: 600; color: #713f12;"></p>
          </div>

          <p style="font-size: 11px; color: var(--text-muted); margin-top: 15px;">
            * Disclaimer: Model beroperasi pada domain tertutup 10 kelas tomat PlantVillage untuk keperluan akademik tugas besar TIF701.
          </p>
        </div>
      </div>
    </div>

    <footer>
      Kelompok 1 TIF701 Kecerdasan Buatan &copy; 2026. Seluruh hak cipta dilindungi.
    </footer>
  </div>

  <script>
    let currentImageData = null;

    function handleFileSelect(e) {
      const file = e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = function(evt) {
        currentImageData = evt.target.result;
        showPreview(currentImageData);
      };
      reader.readAsDataURL(file);
    }

    // Drag and drop
    const dropZone = document.getElementById('dropZone');
    dropZone.addEventListener('dragover', (e) => { e.preventDefault(); dropZone.style.borderColor = '#3b82f6'; });
    dropZone.addEventListener('dragleave', (e) => { e.preventDefault(); dropZone.style.borderColor = '#cbd5e1'; });
    dropZone.addEventListener('drop', (e) => {
      e.preventDefault();
      dropZone.style.borderColor = '#cbd5e1';
      const file = e.dataTransfer.files[0];
      if (file) {
        const reader = new FileReader();
        reader.onload = (evt) => { currentImageData = evt.target.result; showPreview(currentImageData); };
        reader.readAsDataURL(file);
      }
    });

    function loadSample(sampleName) {
      fetch('/sample/' + sampleName)
        .then(r => r.json())
        .then(data => {
          if (data.image_data) {
            currentImageData = data.image_data;
            showPreview(currentImageData);
          }
        });
    }

    function showPreview(dataUrl) {
      document.getElementById('previewImg').src = dataUrl;
      document.getElementById('previewBox').style.display = 'block';
      document.getElementById('predictBtn').disabled = false;
    }

    function runPrediction() {
      if (!currentImageData) return;
      const btn = document.getElementById('predictBtn');
      btn.disabled = true;
      btn.innerText = "Memproses Inferensi...";

      fetch('/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ image_data: currentImageData })
      })
      .then(r => r.json())
      .then(res => {
        btn.disabled = false;
        btn.innerText = "Jalankan Prediksi AI";
        renderResult(res);
      })
      .catch(err => {
        btn.disabled = false;
        btn.innerText = "Jalankan Prediksi AI";
        alert("Gagal melakukan prediksi: " + err);
      });
    }

    function renderResult(res) {
      document.getElementById('placeholder').style.display = 'none';
      document.getElementById('resultContainer').style.display = 'block';

      const top1 = res.top_k[0];
      const isHealthy = top1.label === 'Tomato___healthy';

      const badge = document.getElementById('statusBadge');
      badge.innerText = isHealthy ? "KONDISI OPTIMAL" : "TERINDIKASI PENYAKIT";
      badge.className = isHealthy ? "res-badge" : "res-badge danger";

      document.getElementById('resTitle').innerText = res.disease_info.nama || top1.display_name;
      document.getElementById('resPathogen').innerText = "Patogen Penyebab: " + (res.disease_info.patogen || "-");
      document.getElementById('resConfidence').innerText = (top1.confidence * 100).toFixed(2) + "%";
      document.getElementById('resLatency').innerText = res.inference_latency_ms.toFixed(1) + " ms";

      // Bars
      let barsHtml = "";
      res.top_k.forEach(item => {
        const pct = (item.confidence * 100).toFixed(1);
        barsHtml += `
          <div class="prob-bar">
            <div class="prob-header">
              <span>${item.display_name}</span>
              <span>${pct}%</span>
            </div>
            <div class="bar-bg">
              <div class="bar-fill" style="width: ${pct}%"></div>
            </div>
          </div>
        `;
      });
      document.getElementById('probBars').innerHTML = barsHtml;

      // Advice
      document.getElementById('adviceText').innerText = "Gejala: " + (res.disease_info.gejala || "-");
      document.getElementById('adviceAction').innerText = "Saran Tindakan: " + (res.disease_info.rekomendasi || "-");
    }
  </script>
</body>
</html>
"""

class PlantCareServer(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Mute normal GET logs
        return

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode("utf-8"))
        elif self.path.startswith("/sample/"):
            sample_name = self.path.split("/sample/")[-1]
            sample_candidates = [
                BASE_DIR / "demo_samples" / sample_name,
                PLANTCARE_DIR / "demo_samples" / sample_name
            ]
            sample_file = next((f for f in sample_candidates if f.exists()), None)
            if sample_file:
                with open(sample_file, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode("utf-8")
                mime = "image/jpeg" if sample_name.endswith((".jpg", ".jpeg")) else "image/png"
                data_uri = f"data:{mime};base64,{b64}"
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"image_data": data_uri}).encode("utf-8"))
            else:
                self.send_response(404)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/predict":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            try:
                req = json.loads(body.decode("utf-8"))
                image_data = req.get("image_data", "")
                if "," in image_data:
                    image_data = image_data.split(",", 1)[1]
                img_bytes = base64.b64decode(image_data)

                # Simpan sementara untuk diinferensi
                temp_path = BASE_DIR / "_temp_infer.jpg"
                with open(temp_path, "wb") as f:
                    f.write(img_bytes)

                t0 = time.perf_counter()
                res = predictor.predict_image(temp_path, top_k=3)
                latency = (time.perf_counter() - t0) * 1000.0

                top1_label = res["top_k"][0]["label"]
                disease_info = DISEASE_INFO.get(top1_label, {
                    "nama": res["top_k"][0]["display_name"],
                    "patogen": "Patogen Spesifik Tanaman Tomat",
                    "gejala": "Pola lesi atau deformasi visual daun khas kelas infeksi.",
                    "rekomendasi": "Lakukan sanitasi kebun dan periksa perkembangan tanaman secara berkala."
                })

                response_payload = {
                    "status": "success",
                    "top_k": res["top_k"],
                    "inference_latency_ms": latency,
                    "disease_info": disease_info
                }
                
                if temp_path.exists():
                    temp_path.unlink()

                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(response_payload).encode("utf-8"))
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

def main():
    port = 8501
    server_address = ("127.0.0.1", port)
    
    # Coba port alternatif jika 8501 dipakai
    try:
        httpd = HTTPServer(server_address, PlantCareServer)
    except OSError:
        port = 8080
        server_address = ("127.0.0.1", port)
        httpd = HTTPServer(server_address, PlantCareServer)

    url = f"http://127.0.0.1:{port}"
    print(f"\n========================================================")
    print(f" PlantCare-AI Web Demo Berhasil Dijalankan!")
    print(f" Buka URL berikut di browser Anda: {url}")
    print(f" Tekan Ctrl + C di terminal ini untuk menghentikan server")
    print(f"========================================================\n")

    # Buka browser otomatis
    try:
        webbrowser.open(url)
    except Exception:
        pass

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] Server demo dihentikan.")
        httpd.server_close()

if __name__ == "__main__":
    main()
