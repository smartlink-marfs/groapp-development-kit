# Runner: Codex — api-design

Belum diuji end-to-end. Langkahnya mengikuti [generic.md](generic.md) dengan catatan berikut.

## Memuat

Instruksikan Codex untuk membaca `api-design/PROTOCOL.md` di awal sesi, lalu membaca skill yang dibutuhkan per fase dari `api-design/skills/`.

## Catatan

- Jalankan dalam satu sesi. Gate G1 dan G2 adalah jeda untuk user.
- Subagent tidak dipakai. ERD (`erd-physical-design`), cek ERD, lalu OpenAPI (`openapi-authoring`, satu file per epic) dijalankan berurutan di sesi yang sama. Untuk mode fragmen, jalankan per kelompok secara berurutan.
- Verifikasi bahwa Codex membaca file skill dari path relatif; jika tidak, salin isi skill ke konteks sesi.
- Skill merujuk `../../references/` untuk constitution. Pastikan folder `references/` ikut terbaca.
