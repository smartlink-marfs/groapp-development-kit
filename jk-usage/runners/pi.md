# Runner adapter: Pi

## Status

Placeholder. Counter token Pi belum diverifikasi di instalasi yang dipakai, jadi adapter ini belum boleh dipakai untuk mengisi `--usage-json`.

## Yang perlu diverifikasi

1. Lokasi transcript atau log Pi per sesi (`pi --help`, dokumentasi, atau direktori konfigurasi Pi).
2. Apakah ada counter **kumulatif** per sesi. Jika counter hanya per-turn, jumlahkan semua turn dan tulis itu sebagai satu snapshot.
3. Pemetaan field ke `input`, `output`, `cache_read`, `cache_write`, dan `model`.

Sampai ketiganya terverifikasi, pakai `runners/generic.md` dengan timer `partial`.

## Setelah terverifikasi

Ganti file ini dengan:
- path counter dan contoh baris asli (disanitasi),
- perintah pembacaan dan konversi ke `--usage-json`,
- aturan khusus Pi (mis. bagaimana sesi Pi diganti atau dilanjutkan).

Jangan menebak skema. Jika tidak ada counter yang bisa dibuktikan, tetap pakai input manual dengan `partial`.
