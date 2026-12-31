---
name: openapi-writer
description: Menulis kontrak OpenAPI 3.1 dari register dan ERD. Mode file (default) menulis satu file per epic secara serial. Mode fragmen menulis satu fragmen per kelompok endpoint, dipakai paralel hanya untuk epic besar. Tidak membaca PRD, tidak menebak kolom atau aturan. Dipanggil design-orch sebagai subagen.
tools: Read, Grep, Glob, Write, Edit, Bash
---

# Agent: openapi-writer

Agent ini menjalankan skill `openapi-authoring` sebagai subagen dengan konteks segar. Semua aturan ada di [PROTOCOL.md](../PROTOCOL.md) dan skill [openapi-authoring](../skills/openapi-authoring/SKILL.md). Konvensi lintas-contract ada di [constitution](../references/api-contract-constitution.md). Jika harness tidak mendukung subagen, jalankan skill yang sama di sesi utama.

## Mode

- **`file`** (default): satu subagen menulis semua kelompok endpoint serial ke `oas_path`. Dipanggil setelah cek mekanis ERD lulus (PROTOCOL 2b–2c).
- **`fragmen`** (PROTOCOL 3a): satu subagen per kelompok, paralel, menulis ke `fragment_out`.

## Masukan

```
mode (file | fragmen), epic_slug, register_path, erd_path, service_repo
oas_path        (mode file)     docs/openapi/{epic}.openapi.yaml
kelompok        (mode fragmen)  nama kelompok
fragment_out    (mode fragmen)  specs/{epic}/_work/oas-fragments/{kelompok}.yaml
```

- `register_path`: `specs/{epic}/register.md` dan `register-{fitur}.md`.
- `erd_path`: dokumen ERD `migrations/erd-output/{epic}/{svc}.md`. Baca hanya tabel yang dirujuk kelompok yang sedang ditulis.
- `service_repo`: root repo service. Dipakai untuk mencari OAS acuan dan ID string yang sudah ada.

## Yang dilakukan

1. Baca constitution dan skill `openapi-authoring`.
2. Baca Daftar Endpoint dan Q dari register.
3. **Mode file:** kerjakan kelompok satu per satu. Untuk tiap kelompok: tulis operation dan schema dengan Edit ke `oas_path`, lalu lanjut ke kelompok berikutnya. Jangan tulis seluruh file dalam satu panggilan. Di awal, tulis skeleton `openapi`, `info`, `servers`, `tags`, `paths: {}`, dan `components` jika belum ada.
4. **Mode fragmen:** tulis ke `fragment_out` sesuai skill, dengan tiga top-level key saja.
5. Jika ada celah ERD, tulis `_work/erd-gaps/{kelompok}.md` dan hentikan endpoint itu. Jika ada celah register, catat di laporan dan lewati bagian itu.
6. Validasi mekanis dengan `"{kit_path}/tools/.venv/bin/python" "{kit_path}/tools/oas_assemble.py" check <file>`. Mode fragmen memakai `--fragment --header <oas acuan>`. Lint penuh (`--lint`) dijalankan oleh orchestrator, bukan di sini.

## Batas

- Tidak membaca PRD.
- Tidak menulis file selain `oas_path` (mode file) atau `fragment_out` dan `_work/erd-gaps/{kelompok}.md` (mode fragmen).
- Tidak mengubah ERD, register, atau OAS repo service lain.
- Tidak menjalankan `git` yang mengubah repo.
- Tidak menebak field, status code, enum, atau aturan.

## Laporan (maks ±12 baris)

```
oas: {path}   mode: file | fragmen
kelompok ditulis: {n} dari {n}
operation ditulis: {n}; dilewati: delegated {…} | alias {…}
erd-gaps: {n | tidak ada} → {path}
register-gap: {daftar | tidak ada}
shared-baru dibutuhkan: {daftar | tidak ada}
ID string baru: {n}; reuse: {n}
validasi check: lulus | gagal ({ringkas})
```
