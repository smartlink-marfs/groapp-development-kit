---
name: ddl-generation
description: Membuat SQL migration PostgreSQL dari dokumen ERD yang sudah beku. Perubahan additive dan breaking, pola expand-then-contract, penempatan file di working tree submodule DDL. Gunakan setelah ERD disetujui (G2), atau saat user meminta DDL dari ERD. Tidak mengeksekusi SQL.
---

# DDL generation

Skill ini mengubah ERD yang sudah beku menjadi file SQL migration. Aturan fase dan gate ada di [PROTOCOL.md](../../PROTOCOL.md).

## Masukan

- Dokumen ERD `migrations/erd-output/{epic}/{svc}.md` (sumber utama)
- Master `migrations/erd/{svc}.mmd` (untuk membandingkan dengan skema existing)
- Skill `erd-physical-design` untuk aturan tipe dan constraint

Jika ERD belum beku (belum melewati G2), berhenti dan beri tahu user.

## Aturan

1. **Hanya dari ERD.** Jangan menambah kolom, index, atau constraint yang tidak ada di ERD. Jika ditemukan kekurangan, laporkan, jangan diam-diam diperbaiki.
2. **Additive** boleh langsung dibuat: CREATE TABLE, ADD COLUMN (nullable atau dengan default), ADD INDEX (`CONCURRENTLY` bila tabel sudah berisi data).
3. **Breaking** (DROP, RENAME, ubah tipe, DROP TABLE, menambah NOT NULL tanpa default pada tabel berisi): wajib persetujuan user. Jangan dibuat tanpa persetujuan.
4. **Expand-then-contract.** Perubahan yang butuh dua tahap dibagi: tahap expand (tambah kolom baru, isi, dual-write) lalu tahap contract (hapus yang lama) di migration terpisah.
5. **Satu file per tahap**, dengan nama urut dan deskriptif, mengikuti konvensi yang sudah ada di folder migrasi submodule.
6. **Idempoten** bila memungkinkan (`IF NOT EXISTS` untuk create, pengecekan untuk alter).
7. **Setiap FK** mengikuti `ON DELETE` dan `ON UPDATE` dari ERD. Setiap enum dibuat sebagai nilai persis dari ERD.
8. **Tidak ada eksekusi.** Skill hanya menulis file. Menjalankan migration ke database adalah keputusan user di luar kit.

## Penempatan

- Output ditulis ke working tree submodule DDL, bukan ke repo service.
- Kit tidak melakukan `git add`, commit, atau push.
- Laporkan path file yang dibuat. User yang meng-commit di repo DDL.

## Pola down migration

Setiap migration additive menyertakan langkah rollback yang jelas di komentar: apa yang dibalik dan urutannya. Rollback untuk breaking change ditulis sebagai catatan manual, bukan otomatis.

## Validasi sebelum lapor

- [ ] Setiap tabel, kolom, index, dan constraint di SQL ada di ERD (dan sebaliknya)
- [ ] Setiap FK punya ON DELETE/UPDATE sesuai ERD
- [ ] Setiap perubahan breaking sudah disetujui user, atau ditandai menunggu
- [ ] Nama file mengikuti konvensi folder migrasi
- [ ] Tidak ada eksekusi SQL terjadi

## Referensi teknis PostgreSQL

Aturan detail PostgreSQL (tipe, index, partisi, locking) ada di skill `postgresql-design` di kit ini. **Status: belum disalin.** Sebelum skill itu disalin, gunakan aturan di `erd-physical-design` sebagai acuan.

## Laporan

```
migration ditulis: {daftar path}
additive: {n} · breaking (menunggu persetujuan): {n}
selisih dengan ERD: {0 | daftar}
```
