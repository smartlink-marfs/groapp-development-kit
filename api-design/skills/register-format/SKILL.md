---
name: register-format
description: Format register.md dan register-{fitur}.md hasil analisa PRD, aturan ID stabil (AC, E, T, R, Q), aturan sumber wajib, format pertanyaan (Q), dan mode revisi. Gunakan saat membuat atau memperbarui register dari PRD, atau saat menulis jawaban Q ke register.
---

# Register format

Skill ini mengatur bentuk register. Aturan alur fase, gate, dan batas ada di [PROTOCOL.md](../../PROTOCOL.md). Skill ini tidak mengulang aturan tersebut.

## Prinsip

1. **Setiap baris punya sumber.** Sumber berupa nomor baris PRD (`L120-134`) dan/atau ID (`AC-DRK-VIEW-01`). Baris tanpa sumber bukan fakta: jadikan Q atau buang.
2. **Dilarang mengarang** endpoint, field, enum, formula, atau aturan. Jika PRD diam, buat Q.
3. **Baca bertahap, tulis bertahap.** Setiap potongan PRD langsung ditulis ke register sebelum potongan berikutnya dibaca.
4. **ID stabil.** `AC-`, `E-`, `T-`, `R-`, `Q-` tidak pernah dipakai ulang. Baris yang gugur ditandai `dibuang`, tidak dihapus.
5. **Jawaban lebih dulu.** Hal yang sudah dijawab di `answers` tidak ditanyakan lagi. Catat jawabannya dengan rujukan.

## Struktur file

- Epic satu fitur: satu file `register.md`.
- Epic multi-fitur: `register.md` (index, global, Q) plus `register-{fitur}.md` per fitur. Tujuannya agar hilir membaca satu slice.
- Satu file di atas ±900 baris berarti terlalu besar. Pecah per fitur.

### `register.md`

```markdown
# Register — {Epic}
- slug: {slug}   alias: {nama lama, jika ada}
- prd: {path} ({N} baris)   revisi: v1   tanggal: {YYYY-MM-DD}
- primary_service: {svc}   lintas-service: {ya/tidak + daftar}
- fitur: {daftar fitur → file register-*.md}

## Scope & Service
## Rule Global (R-g*)
| R | Aturan | Sumber | Berlaku untuk |
## Daftar Endpoint (indeks)
| E | Method | Path | Label | Service | Fitur/File | AC |
## Pertanyaan (Q)
## Di luar API
## Riwayat revisi
```

### `register-{fitur}.md`

```markdown
## AC
| AC | Sumber | Ringkasan | → E |

## Endpoint
### E-n — {METHOD} {path} — {New|Modify|Delegated}
- AC: … | Role: … | Service: …
- Tabel: T-n (status, kolom dipakai) | Access pattern: …
- Rule: R-n …
- Request: tabel field | Response: tabel field + SUMBER (T-n.kolom atau formula)
- Side effect: …

## Tabel (T)
| T | Tabel | Service | Status | Kolom dibutuhkan | Catatan |

## Rule (R)
| R | Aturan | Sumber | E |
```

Status tabel (`T`) hanya salah satu dari: `ada-cukup`, `ada-perlu-ubah`, `baru`, `tidak-ada-tabel`, `soft-ref`. Skill ini tidak mendesain tipe, index, atau constraint. Itu tugas `erd-physical-design`.

## Sumber wajib untuk field

Setiap kolom atau angka yang ditampilkan harus punya salah satu:
- `T-n.kolom`, jika diambil langsung dari tabel
- `formula`, dengan keterangan dari apa, periode, filter status, dan pembulatan

Jika sumber atau formula tidak ditulis PRD, buat Q. Jangan menebak.

## Format Q

```
| Q-n | Kategori | Pertanyaan (non-teknis) | Sumber | Kutipan verbatim | Blocking? | Opsi + safe default | Status | Jawaban |
```

- **Kategori** wajib diperiksa satu per satu, jangan hanya soal ambiguitas bahasa:
  1. Asal data (tabel, service, atau proses sumber angka)
  2. Formula (rumus, periode, filter status, zona waktu, pembulatan, mata uang)
  3. Kontradiksi (dua bagian PRD berlawanan)
  4. Kondisi kosong atau batas (data kosong, maksimum, concurrency, data besar)
  5. Akses (role, scope perusahaan atau unit usaha)
  6. Dampak lintas fitur atau service
- **Blocking? = ya** jika tanpa jawaban endpoint atau ERD tidak bisa ditulis benar. **tidak** jika ada safe default yang aman.
- **Satu Q = satu keputusan.** Jangan menggabung topik.
- **Kutipan harus persis** dari PRD, tanpa parafrase.

## Self-check sebelum lapor

- Setiap ID yang tampak di PRD (`AC-`, `US-`, `SC-`, `CF-`) muncul di register, atau tercatat di bagian *Di luar API* dengan alasan satu kalimat.
- Setiap E punya minimal satu AC dan satu R, atau alasan "tidak ada aturan khusus".
- Setiap field tampil punya sumber atau Q.
- Setiap Q punya kutipan verbatim dan nomor baris.
- Tidak ada Q yang jawabannya sudah ada di `answers`.
- Path mengikuti konstitusi: segment kebab-case, noun jamak, path param camelCase, query param kebab-case.

## Mode revisi

Jika register sudah ada, jangan menimpa. Tambahkan baris baru dengan ID baru. Tandai baris yang berubah `rev: vN`, baris yang gugur `dibuang`, lalu catat di *Riwayat revisi*: apa, kenapa, dan sumber perubahannya. Mode ini dipakai untuk jawaban G1 dan feedback PO/UX.
