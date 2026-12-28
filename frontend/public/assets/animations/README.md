# Animasi (Lottie)

Folder ini disiapkan sesuai struktur project asli untuk file Lottie JSON
(mis. animasi koran, detektif, stempel).

Di build saat ini, semua animasi state (idle/processing/result) sudah
diimplementasikan langsung dengan Framer Motion + SVG inline di dalam
`src/components/scanner/*.jsx` — tidak butuh file Lottie eksternal, jadi
folder ini masih kosong.

Kalau kamu punya file Lottie asli (mis. dari LottieFiles) dan ingin
menggantinya:
1. Taruh file `.json` di sini.
2. `npm install lottie-react`
3. Render dengan `<Lottie animationData={...} />` di komponen terkait.
