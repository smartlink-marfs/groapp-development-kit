---
name: openapi-authoring
description: Menulis fragmen OpenAPI 3.1 per kelompok endpoint dari register dan ERD. Aturan fragmen (tiga top-level key), description operation, enum literal dari ERD, examples, ID string, dan format celah ERD (erd-gaps). Gunakan saat menulis atau memperbarui kontrak OpenAPI untuk epic.
---

# OpenAPI authoring

Skill ini menulis kontrak per kelompok endpoint. Aturan fase, gate G2, dan batas ada di [PROTOCOL.md](../../PROTOCOL.md). Aturan konvensi lintas-contract ada di [constitution](../../references/api-contract-constitution.md) (normatif; jika bertentangan dengan skill ini, constitution yang berlaku).

## Sumber

Hanya ini yang boleh dibaca:
- Register: baris Daftar Endpoint untuk kelompok ini, plus `register-{fitur}.md` untuk E, AC, T, R-nya.
- Dokumen ERD: hanya tabel yang dirujuk kelompok ini (kolom, tipe, nullable, enum, UNIQUE, FK).
- Constitution: `../../references/api-contract-constitution.md`.
- Nama `components.parameters` dan `components.responses` bersama dari satu OAS acuan di repo service (`docs/openapi/*.openapi.yaml`). Jangan membaca seluruh file.
- ID string yang sudah ada: `grep` pada kolom ID String di OAS repo service, sebelum membuat yang baru.

**Dilarang** membaca PRD. Jika informasi tidak ada di sumber, jangan ditebak.

## Mode penulisan

Default: tulis langsung ke `docs/openapi/{epic}.openapi.yaml` (satu file), per kelompok endpoint dengan Edit. Mode fragmen hanya bila PROTOCOL bagian 3a memilihnya. Aturan di bawah berlaku untuk keduanya, kecuali bila ditulis khusus untuk fragmen.

## Bentuk fragmen (mode fragmen saja)

Satu fragmen YAML dengan **hanya** tiga top-level key:

```yaml
tags: [...]          # tag milik kelompok ini (name + description)
paths: {...}         # operation kelompok ini
components:
  schemas: {...}     # schema kelompok ini
```

Fragmen digabung oleh `tools/oas_assemble.py merge` menjadi satu file kontrak. Di mode satu file, bagian ini tidak dipakai.

## Aturan

- **Nama schema diawali nama fitur atau kelompok**, misalnya `DrkListItem`. Ini mencegah bentrok antar fragmen paralel. Di mode satu file, tetap dipakai agar konsisten.
- **Parameter dan response bersama** (`Authorization`, `XCompanyId`, `IdempotencyKey`, `ValidationError`, `BusinessRuleError`, `Unauthorized`, `Forbidden`, `NotFound`, `ConflictDuplicate`, `InternalServerError`) hanya direferensikan dengan `$ref`. **Tidak didefinisikan di fragmen.** Jika yang dibutuhkan belum ada di OAS acuan, catat sebagai `shared-baru` di laporan.
- **Penamaan** mengikuti constitution: path segment kebab-case noun jamak; path param camelCase; query param kebab-case; JSON key camelCase; header Pascal-Case; namespace `/{service}/v1/…`.
- **OpenAPI 3.1.0:**
  - nullable: `type: [string, "null"]`. Tidak ada `nullable: true`.
  - `examples` (plural). Tidak ada `example` singular.
  - `exclusiveMinimum` dan `exclusiveMaximum` numerik.
- **Uang atau desimal presisi:** `type: string` dengan pola desimal, scale didokumentasikan.
- **Tanggal:** ISO 8601 string. **ID:** UUID string. **Field media:** `{field}Id: string`.
- **Enum endpoint wajib ditulis di OpenAPI.** FE membaca enum dari sini lewat `api-sync` (orval), jadi enum tidak boleh hanya ada di ERD.
  - Nilai literal sama persis dengan ERD. Tidak ada nilai kustom.
  - Jika data diteruskan apa adanya dari kolom enum, tulis enum di schema response/request.
  - Jika data diolah (dipetakan, digabung, atau diganti label), tulis enum hasil olahan dan catat sumbernya di `### Sumber Data`.
- **Tidak mengulang detail skema dari ERD.** Tipe kolom, nullable, UNIQUE, dan FK cukup di ERD. OpenAPI hanya memuat yang dibutuhkan kontrak. UNIQUE tetap dipakai untuk menentukan ID string duplicate (lihat ID string).
- **Pagination** 2XX berada di `data.pagination`, bukan `metadata`.
- **Non-2XX:** tidak ada `data` di root. `errors[]` hanya untuk 422.
- **Tag:** setiap tag yang dipakai dideklarasikan. Satu tag modul per kelompok. Tidak ada variasi ejaan.
- **Endpoint `Delegated` dan alias tidak dibuat operation.** Catat di laporan.
- **Satu operation per E-n.** `operationId` camelCase `{method}{Resource}`.

## Description operation (urutan wajib, markdown)

1. `**Label:**` New | Modify (sebut dasar reuse) | Delegated
2. `**Sumber:**` ID AC, plus E dan R, misalnya `AC-DRK-VIEW-01 · E-3 · R-7`
3. `**Tujuan:**` 1–2 kalimat
4. `**Pre-requisite:**` auth, role, status resource, Idempotency-Key bila perlu
5. `### Conditional Logic`: validasi, cabang, replay atau idempotency
6. `### Side Effects`: notifikasi, audit log, event, cache, job
7. `### Keputusan Desain`: hal non-obvious beserta alasan; jawaban Q yang dipakai (`Q-n → keputusan`). Hanya bila ada keputusan non-obvious; jika tidak ada, tulis `—`.
8. `### Sumber Data`: **hanya** untuk field response yang tidak langsung berasal dari kolom dengan nama sama. Format `field ← T-n.kolom` atau `field ← formula: …`. Field yang langsung dari kolom tidak perlu ditulis. Field tanpa sumber sama sekali adalah celah, bukan karangan.
9. `### Apidog Folder`: `{epic} / {fitur} / {aksi}`
10. `### ID String`: tabel `Field | Kondisi | Respon Sistem | ID String`, hanya untuk ID yang dipakai endpoint ini

Tidak ada mock script, `\n` yang di-escape di description, atau daftar pertanyaan global di fragmen.

## Examples

- Setiap response 2XX punya `examples:`, minimal `default`.
- List tambah `emptyResult`.
- Satu entry per cabang state transition.
- Nilai `code` pada example error harus sama persis dengan ID string di tabel.

## ID string

Format: `{domain}.error.{field}.{rule}.{display}`. Display: `.inline`, `.toast`, `.banner`, atau `.modal`. `.inline` berarti field error di `errors[]`.

- Reuse ID existing **persis** bila kondisi, field atau resource, dan display sama. Cari lintas OAS dengan grep.
- ID baru mengikuti kosakata `rule` dari skill `api-id-string`. Skill itu belum disalin ke kit (lihat catatan di PROTOCOL).
- Satu kondisi = satu ID. Dua ID untuk kondisi yang sama tidak boleh ada.

## Celah ERD (erd-gaps)

Jika endpoint butuh kolom, tabel, atau index yang tidak ada di ERD, tulis satu baris per celah ke `_work/erd-gaps/{kelompok}.md`:

```
| Endpoint | Tabel | Kebutuhan | Alasan (AC/E/R) | Usulan (kolom baru | turunan dari … | index) |
```

Lalu **hentikan endpoint itu**. Jangan menulis operation setengah jadi. Lanjutkan endpoint lain yang tidak terdampak. Jangan mengubah ERD.

## Celah register (register-gap)

Field, aturan, atau formula yang tidak ada di register, atau Q-nya belum terjawab tanpa safe default: jangan diisi. Catat di laporan dengan E-n dan bagian yang kurang, lalu lewati bagian itu.

## Validasi diri (sebelum lapor)

Validasi mekanis dengan `tools/oas_assemble.py check <file>`: `$ref` lokal, `nullable:`, `example:` singular, `examples` di setiap 2XX, operationId unik, dan tag dideklarasikan. Lint penuh dengan `--lint`.

- [ ] YAML valid; di mode fragmen, hanya tiga key top-level
- [ ] Setiap E-n non-delegated punya operation, atau tercatat di erd-gaps atau register-gap
- [ ] Tidak ada `nullable:`, `example:` singular, atau definisi parameter atau response bersama di fragmen
- [ ] Setiap `$ref` mengarah ke schema milik fragmen, atau ke nama parameter atau response bersama yang ada di OAS acuan
- [ ] Setiap enum endpoint literal sama dengan ERD (kecuali sudah diolah, dan itu tercatat di Sumber Data)
- [ ] Setiap field response yang tidak langsung dari kolom punya `### Sumber Data`
- [ ] Setiap 2XX punya `examples:` plural
- [ ] ID string: suffix valid, tidak duplikat, reuse sudah dicek
- [ ] Naming path dan param sesuai constitution

Lint penuh (`redocly lint`) dijalankan lewat `--lint`, setelah file lengkap.

## Laporan

```
fragmen: {path}
operation ditulis: {n} dari {n} kelompok (E-n → operationId)
dilewati: delegated {…} | alias {…}
erd-gaps: {n baris | tidak ada} → {path}
register-gap: {daftar | tidak ada}
shared-baru dibutuhkan: {daftar | tidak ada}
ID string baru: {n}; reuse: {n}
```
