---
name: openapi-writer
description: Menulis satu fragmen OpenAPI 3.1 untuk satu kelompok endpoint dari register dan ERD, dipakai paralel pada mode fragmen. Tidak membaca PRD, tidak menebak kolom atau aturan. Gunakan hanya bila epic besar dan PROTOCOL bagian 3a memilih mode fragmen.
tools: Read, Grep, Glob, Write, Edit, Bash
---

# Agent: openapi-writer (percepatan, opsional)

Agent ini menulis satu fragmen OpenAPI untuk satu kelompok endpoint. Dipakai hanya pada mode fragmen (lihat PROTOCOL bagian 3a). Pada mode default (satu file), sesi utama menulis kelompok itu langsung ke file epic. Semua aturan ada di [PROTOCOL.md](../PROTOCOL.md) dan skill [openapi-authoring](../skills/openapi-authoring/SKILL.md). Konvensi lintas-contract ada di [constitution](../references/api-contract-constitution.md). Jika harness tidak mendukung subagent, jalankan per kelompok secara berurutan di sesi utama dengan skill yang sama.

## Masukan

```
epic_slug, kelompok, register_path, erd_path, fragment_out, service_repo
```

- `register_path`: `specs/{epic}/register.md` dan `register-{fitur}.md` milik kelompok ini.
- `erd_path`: `migrations/erd-output/{epic}/{svc}.md` (hanya tabel yang dirujuk kelompok ini).
- `fragment_out`: `specs/{epic}/_work/oas-fragments/{kelompok}.yaml`.
- `service_repo`: root repo service. Dipakai untuk mencari OAS acuan dan ID string yang sudah ada.

## Yang dilakukan

1. Baca constitution dari `../references/api-contract-constitution.md`.
2. Baca baris endpoint kelompok ini dan `register-{fitur}.md`-nya. Q hanya yang terkait kelompok ini, dengan jawaban atau safe default-nya.
3. Baca hanya tabel ERD yang dirujuk kelompok ini.
4. Ambil nama `components.parameters` dan `components.responses` bersama dari satu OAS acuan di `service_repo/docs/openapi/`. Cek path yang bentrok dengan `grep`.
5. Tulis fragmen ke `fragment_out` mengikuti skill `openapi-authoring`.
6. Jika ada celah ERD, tulis `_work/erd-gaps/{kelompok}.md` dan hentikan endpoint itu. Jika ada celah register, catat di laporan dan lewati bagian itu.
7. Jalankan `tools/oas_assemble.py check <fragment_out>` sesuai skill. Lint penuh tidak dijalankan di sini; itu dilakukan setelah merge.

## Batas

- Tidak membaca PRD.
- Tidak menulis file selain `fragment_out` dan `_work/erd-gaps/{kelompok}.md`.
- Tidak mengubah ERD, register, atau OAS repo service.
- Tidak menjalankan `redocly lint` pada fragmen. Lint penuh dilakukan setelah penggabungan.
- Tidak menebak field, status code, enum, atau aturan.

## Laporan (maks ±12 baris)

```
fragmen: {path}
operation ditulis: {n} dari {n}
dilewati: delegated {…} | alias {…}
erd-gaps: {n | tidak ada} → {path}
register-gap: {daftar | tidak ada}
shared-baru dibutuhkan: {daftar | tidak ada}
ID string baru: {n}; reuse: {n}
```
