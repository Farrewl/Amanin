# Panduan Build APK — Capacitor.js

Panduan ini mengemas `frontend/` (React + Vite) menjadi APK Android
menggunakan Capacitor.js, sesuai Prompt 4. Ini adalah **panduan manual** —
langkah-langkah di bawah perlu kamu jalankan sendiri di mesin yang punya
Android Studio terpasang (sandbox tempat kode ini dibuat tidak punya Android
SDK/emulator, jadi APK tidak bisa di-compile di sini).

## Prasyarat

- Node.js 18+ dan npm (untuk build web assets).
- [Android Studio](https://developer.android.com/studio) terpasang (menyertakan Android SDK).
- JDK 17 (biasanya sudah dibundel dengan Android Studio terbaru).
- Backend FastAPI sudah di-deploy ke server cloud (Render/Railway/HuggingFace
  Spaces/dst) dan bisa diakses via HTTPS — APK di HP tidak bisa memanggil
  `localhost` di laptop kamu.

---

## 1. Install paket Capacitor

Dari dalam folder `frontend/`:

```bash
npm install @capacitor/core @capacitor/cli @capacitor/android
```

(Paket-paket ini sudah dicantumkan di `package.json` project ini sebagai
devDependencies, jadi `npm install` biasa di awal project sudah cukup —
perintah di atas berguna kalau kamu mulai dari project React kosong.)

## 2. Inisialisasi Capacitor

```bash
npx cap init "Cyber Detective Hub" com.cyberdetective.hub --web-dir=dist
```

- Argumen pertama: nama app yang tampil di HP.
- Argumen kedua: App ID (format package Java/Kotlin, harus unik — ganti
  `com.cyberdetective.hub` kalau kamu publish ke Play Store dengan identitas
  sendiri).
- `--web-dir=dist`: folder hasil build Vite.

Project ini sudah menyertakan `capacitor.config.json` yang sudah terisi
(appId, appName, webDir, pengaturan splash screen) — kamu bisa lewati
`npx cap init` dan langsung pakai file itu, atau jalankan `cap init` lalu
samakan isinya dengan `frontend/capacitor.config.json`.

## 3. Build web assets

```bash
npm run build
```

Ini menghasilkan folder `dist/` — inilah yang benar-benar dibungkus jadi
APK. **Ulangi langkah ini setiap kali kamu mengubah kode React**, lalu
sinkronkan ulang (langkah 5).

Sebelum build, pastikan `.env` (bukan `.env.example`) berisi
`VITE_API_BASE_URL` yang menunjuk ke backend **cloud** kamu, bukan
`localhost`:

```bash
echo "VITE_API_BASE_URL=https://your-backend-domain.com" > .env
npm run build
```

## 4. Tambahkan platform Android

```bash
npx cap add android
```

Ini men-generate folder `android/` (project Android Studio lengkap) — folder
ini sengaja **tidak** disertakan dalam project yang kamu terima, karena isinya
dibuat otomatis dan sebaiknya di-generate langsung oleh versi Capacitor yang
kamu install (menghindari file basi/tidak cocok).

## 5. Konfigurasi Network Security (akses HTTP/HTTPS ke backend)

Android 9+ memblokir traffic HTTP (cleartext) secara default. Karena backend
kita diakses lewat REST API biasa, kamu perlu file konfigurasi eksplisit:

1. Salin `docs/network_security_config.xml` (di project ini) ke:
   ```
   android/app/src/main/res/xml/network_security_config.xml
   ```
2. Edit domain `your-backend-domain.com` di file itu jadi domain backend
   asli kamu.
3. Tambahkan atribut `android:networkSecurityConfig="@xml/network_security_config"`
   ke tag `<application>` di `android/app/src/main/AndroidManifest.xml` —
   lihat contoh lengkap di `docs/AndroidManifest-snippet.xml`.

Kalau backend kamu sudah HTTPS penuh (sangat disarankan), sebenarnya kamu
tidak *wajib* menambahkan pengecualian cleartext — base-config di file
tersebut sudah default HTTPS-only. Config ini terutama berguna supaya kamu
tetap bisa testing APK debug terhadap `http://10.0.2.2:8000` (backend lokal
lewat emulator) sebelum backend production siap.

## 6. Sinkronkan & buka di Android Studio

```bash
npx cap copy android
npx cap open android
```

- `cap copy`: menyalin `dist/` terbaru + `capacitor.config.json` ke project
  Android.
- `cap open android`: membuka project di Android Studio (GUI).
  Kalau kamu juga mengubah plugin/dependency native (jarang untuk app
  sesederhana ini), pakai `npx cap sync android` sebagai gantinya — itu
  menjalankan `copy` + update dependency native sekaligus.

Dari Android Studio kamu bisa langsung klik ▶ Run untuk deploy ke
emulator/HP yang terhubung.

## 7. Build APK lewat CLI (tanpa GUI Android Studio)

Kalau Android Studio sudah pernah dibuka minimal sekali (supaya Gradle
wrapper & SDK path ke-setup), kamu bisa build langsung dari terminal:

```bash
cd android

# Debug APK (untuk testing, tidak perlu signing) — output ke
# android/app/build/outputs/apk/debug/app-debug.apk
./gradlew assembleDebug

# Release APK (butuh signing config — lihat langkah 8) — output ke
# android/app/build/outputs/apk/release/app-release.apk
./gradlew assembleRelease

# Kalau target-nya Play Store, pakai App Bundle (.aab), bukan .apk:
./gradlew bundleRelease
```

Install ke device/emulator yang terhubung lewat `adb`:

```bash
adb install app/build/outputs/apk/debug/app-debug.apk
```

## 8. (Opsional) Signing untuk release build

Release build butuh keystore supaya bisa di-install/di-publish:

```bash
keytool -genkeypair -v -keystore cyber-detective-release.keystore \
  -alias cyber-detective -keyalg RSA -keysize 2048 -validity 10000
```

Lalu tambahkan `signingConfigs` di `android/app/build.gradle` yang mengarah
ke keystore tersebut, dan referensikan dari `buildTypes.release`. Simpan
keystore & password di luar git (mis. environment variable CI), jangan
pernah di-commit.

---

## Ringkasan alur sehari-hari

Setelah setup awal (langkah 1-6) selesai sekali, workflow rutin saat ada
perubahan kode cukup:

```bash
npm run build        # build ulang React -> dist/
npx cap copy android  # salin dist/ terbaru ke project Android
cd android && ./gradlew assembleDebug   # build APK terbaru
```
