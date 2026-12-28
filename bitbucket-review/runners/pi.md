# Runner adapter: Pi

**Status: placeholder.** Mekanisme skill, prompt template, dan izin shell di Pi belum diverifikasi untuk kit ini.

## Yang perlu diverifikasi sebelum adapter ditulis

1. Cara Pi memuat instruksi dari file di repo (mis. prompt template atau file konteks proyek).
2. Apakah Pi bisa menjalankan `curl` dan `git` read-only, serta bagaimana izin shell diatur.
3. Apakah Pi punya mekanisme sub-agent. Jika tidak, jalankan protokol secara berurutan.
4. Cara Pi membaca variabel environment tanpa mencetaknya.

## Langkah sementara

Ikuti [generic.md](generic.md) sampai adapter Pi siap. Aturan utama tetap berlaku:

- Kredensial hanya dari env.
- Tidak ada write ke Bitbucket tanpa persetujuan eksplisit untuk preview itu.
- Laporan di `reports/bitbucket-pr-review/`.

Setelah diverifikasi, ubah status di [runners/README.md](README.md) dan isi bagian ini dengan langkah konkret.
