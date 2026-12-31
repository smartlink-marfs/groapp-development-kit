# Runner: generic / manual — api-design

Untuk harness apa pun yang bisa membaca markdown dan menjalankan shell. Tidak butuh subagent.

## Langkah

1. Baca `api-design/PROTOCOL.md`. Ini aturan tunggal.
2. Untuk setiap fase, baca skill yang relevan dari `api-design/skills/<nama>/SKILL.md` dan ikuti langkahnya di sesi yang sama.
3. Setiap fase menghasilkan file di `specs/{epic}/` atau `migrations/`. Tulis langsung ke file, jangan hanya di percakapan.
4. Di setiap gate (G1, G2), berhenti dan tampilkan ringkasan ke user. Lanjutkan hanya setelah ada jawaban.
5. Urutan fase 2 tanpa jeda: `erd-physical-design` → cek ERD (`oas_assemble.py erd-check`) → `openapi-authoring` (satu file per epic). Jangan menulis OpenAPI sebelum cek ERD lulus.
6. Validasi OpenAPI dengan `oas_assemble.py check <file> --erd <erd>`. Lint penuh dengan `--lint` (redocly) setelah file lengkap.

## Yang dilakukan tanpa subagent

- Intake PRD: baca per potongan, tulis register per potongan. Jangan memuat seluruh PRD sekaligus.
- Devil's advocate: review per endpoint, catat temuan ke file sebelum lanjut.
- Status: perbarui `specs/{epic}/status.md` setiap selesai satu langkah.

## Batas

Sama dengan `PROTOCOL.md`: tidak ada git commit, push, atau reset. Tidak menulis di luar folder yang disebut protokol.
