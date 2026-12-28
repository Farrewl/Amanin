# Sound Effects

Folder ini disiapkan sesuai struktur project asli (suara ketik, stempel,
sirine). Belum ada file audio di build ini — tidak bisa digenerate secara
otomatis.

Cara menambahkannya:
1. Taruh file `.mp3`/`.wav` di sini (mis. `stamp.mp3`, `siren.mp3`, `type.mp3`).
2. Di komponen terkait (`ResultOverlay.jsx`, dst.), buat instance
   `new Audio('/assets/audio/stamp.mp3')` lalu panggil `.play()` pada
   event yang sesuai (mis. saat stempel muncul).
3. Bungkus dalam try/catch — autoplay audio bisa diblokir browser sebelum
   ada interaksi user.
