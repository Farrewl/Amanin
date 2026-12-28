# Cyber Detective Hub

Web app deteksi URL phishing bergaya koran detektif 1930-an — backend
FastAPI + ML, frontend React (Vite) siap dibungkus jadi APK lewat
Capacitor.js. Dibangun mengikuti 4 "Master Prompt" pada spesifikasi project.

```
Prompt 1 -> backend/           (FastAPI + feature extraction + RandomForest)
Prompt 2 -> frontend/src/      (komponen React + Framer Motion, state idle/processing/result)
Prompt 3 -> frontend/tailwind.config.js + src/styles/index.css (tema Vintage Noir)
Prompt 4 -> docs/APK_BUILD_GUIDE.md + docs/*.xml (panduan & config Capacitor)
```

## Yang perlu kamu tahu sebelum pakai (baca ini dulu)

Beberapa bagian tidak bisa dibuat 100% sesuai literal spesifikasi karena
keterbatasan lingkungan tempat kode ini ditulis (sandbox tanpa akses
internet bebas, tanpa Android SDK). Semuanya tetap berfungsi penuh, tapi
ada beberapa penggantian yang jujur perlu kamu ketahui:

| Spesifikasi asli | Yang benar-benar dibangun | Kenapa |
|---|---|---|
| Dataset dari PhishTank & Kaggle | Dataset **sintetis** (`train_model.py` men-generate ~4.400 URL dari aturan heuristik) | Sandbox ini hanya bisa mengakses pypi/npm/github — tidak ke Kaggle/PhishTank. Ini setara opsi "model dummy" yang disebut eksplisit di Prompt 1. |
| Animasi Lottie JSON | SVG inline + Framer Motion | Lebih ringan, tanpa dependency file eksternal. Folder `public/assets/animations/` disiapkan kalau kamu tetap mau pasang Lottie asli nanti. |
| Sound effects (ketik, stempel, sirine) | Belum ada | File audio biner tidak bisa digenerate otomatis. Folder `public/assets/audio/` + petunjuk pemasangannya sudah disiapkan. |
| Domain age via WHOIS | Diimplementasikan, tapi **default mati** (`ENABLE_WHOIS_LOOKUP=false`) | Menambah 1.5-2.5 detik latency dan sering gagal di lingkungan dengan egress terbatas. Nyalakan di server dengan akses outbound penuh. |
| File APK jadi | Panduan + file konfigurasi (`docs/APK_BUILD_GUIDE.md`) | Compile APK butuh Android Studio/SDK yang tidak tersedia di sandbox ini — sesuai literal Prompt 4 yang memang minta "panduan & file konfigurasi", bukan APK jadi. |
| Subdomain/TLD parsing presisi | Heuristik sederhana (split by dot) | Library seperti `tldextract` butuh download Public Suffix List dari internet saat runtime — tidak dipakai supaya tidak ada dependency jaringan tersembunyi. |

**Akurasi model saat ini (100% pada test set sintetis) mengukur seberapa
baik model memisahkan pola yang KITA generate sendiri — bukan performa di
dunia nyata.** Sebelum dipakai serius, retrain dengan dataset asli (lihat
docstring di `backend/train_model.py`).

## Struktur project

```
cyber-detective-hub/
├── backend/            # FastAPI + ML (Prompt 1)
│   ├── app/
│   │   ├── main.py, config.py
│   │   ├── api/v1/endpoints/  (url_scanner.py, health.py)
│   │   ├── core/feature_extractor.py   (22 fitur URL)
│   │   ├── models/ml_classifier.py + phishing_model.pkl
│   │   └── schemas/scan_schema.py
│   ├── train_model.py  # generate dataset sintetis + training
│   ├── smoke_test.py    # test cepat tanpa perlu server nyala (TestClient)
│   └── requirements.txt
├── frontend/            # React + Vite + Tailwind + Framer Motion (Prompt 2 & 3)
│   ├── src/components/{common,scanner,modules}/
│   ├── src/{context,hooks,services}/
│   ├── tailwind.config.js
│   └── capacitor.config.json
└── docs/
    ├── APK_BUILD_GUIDE.md         # Prompt 4
    ├── network_security_config.xml
    └── AndroidManifest-snippet.xml
```

## Quick start — Backend

**Opsi A: Docker (disarankan kalau tidak mau bikin `venv` di tiap project)**

```bash
cd backend
docker compose up --build
```

Itu saja. Docker akan build image (sekali, di-cache untuk run berikutnya),
lalu jalankan server di `http://localhost:8000` dengan live-reload aktif
(ubah kode di `app/`, server otomatis restart). Stop dengan `Ctrl+C`, atau
`docker compose down` untuk mematikan + hapus container-nya.

Tidak ada `pip install` yang menyentuh mesin kamu sama sekali — semua
dependency ada di dalam image, terisolasi dari project lain. Kalau mau
bersih-bersih total: `docker rmi backend-backend` (atau cek nama image
dengan `docker images`) untuk hapus image-nya, beres, tidak ada folder
sisa yang ketinggalan seperti `venv/` yang gampang kelupaan.

Tanpa `docker-compose`, dua perintah manual yang setara:
```bash
docker build -t cyber-detective-backend .
docker run -p 8000:8000 cyber-detective-backend
```

**Opsi B: virtual environment (kalau tidak pakai Docker)**

```bash
cd backend
python3 -m venv venv
source venv/bin/activate      # Windows (PowerShell): venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

> Di Debian/Ubuntu terbaru (Python 3.12+), `pip install` langsung ke sistem
> akan gagal dengan error `externally-managed-environment` (PEP 668) — itu
> kenapa langkah di atas pakai virtual environment (`venv`). Jalan pintas
> kalau kamu tidak mau pakai venv: tambahkan flag `--break-system-packages`
> ke perintah `pip install`, tapi ini menimpa Python sistem jadi kurang
> disarankan di luar mesin dev sekali pakai.

`phishing_model.pkl` sudah disertakan (sudah dilatih) — kamu tidak perlu
jalankan `python train_model.py` lagi kecuali mau retrain dari nol atau
ganti dataset.

Cek cepat tanpa server manapun (bagus untuk CI):

```bash
python smoke_test.py
```

Endpoint utama: `POST http://localhost:8000/api/v1/detect/url`
```json
{ "url": "https://example.com" }
```
Dokumentasi interaktif otomatis: `http://localhost:8000/docs`

## Quick start — Frontend

```bash
cd frontend
npm install
cp .env.example .env    # lalu isi VITE_API_BASE_URL kalau backend tidak di localhost:8000
npm run dev              # dev server, default http://localhost:5173
npm run build             # build production ke dist/ (sudah diverifikasi sukses)
```

## Build APK

Lihat `docs/APK_BUILD_GUIDE.md` — mencakup install Capacitor, `cap init`,
`cap add android`, konfigurasi Network Security Config supaya APK boleh
mengakses backend, sampai build lewat Gradle CLI tanpa GUI.

## Langkah lanjutan yang masuk akal

- **Retrain dengan data asli**: download dataset phishing dari Kaggle/PhishTank,
  ganti `build_dataset()` di `train_model.py` supaya membaca CSV asli
  (url, label), sisanya tidak perlu diubah.
- **Dashboard Hub modular** (Fase 3 roadmap): tambahkan routing (mis.
  `react-router-dom`) untuk berpindah antar modul (`UrlDetector`,
  `MalwareDetector`, dst.) — struktur foldernya sudah siap di
  `components/modules/`.
- **Lottie & audio asli**: lihat petunjuk di
  `frontend/public/assets/{animations,audio}/README.md`.
- **`tldextract`** untuk parsing domain/subdomain yang presisi (butuh
  environment dengan akses ke publicsuffix.org).
