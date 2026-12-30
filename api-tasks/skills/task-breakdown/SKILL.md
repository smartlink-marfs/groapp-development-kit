---
name: task-breakdown
description: Memecah kontrak OpenAPI yang sudah beku dan register menjadi daftar task implementasi API di specs/{epic}/tasks.md, urut dependensi (migration, repository, service, handler, test), dengan kriteria selesai dan estimasi. Gunakan setelah kontrak dibekukan, atau saat user meminta breakdown task dari epic.
---

# Task breakdown

Skill ini menghasilkan `tasks.md` dari kontrak beku. Aturan unit task, gate G3, dan batas ada di [PROTOCOL.md](../../PROTOCOL.md).

## Masukan

- `docs/openapi/{epic}.openapi.yaml` (kontrak beku, sumber endpoint dan status code)
- `specs/{epic}/register.md` dan `register-*.md` (AC dan rule)
- Dokumen ERD (nama tabel dan kolom)

Jika kontrak belum beku (belum melewati G2), berhenti dan beri tahu user.

## Langkah

1. **Peta endpoint.** Ambil daftar operation dari OAS. Lewati `Delegated`. Catat label New atau Modify.
2. **Peta perubahan skema.** Ambil dari ERD: tabel NEW dan ADJUSTED. Setiap perubahan skema menjadi task tersendiri, didahulukan.
3. **Kelompokkan endpoint menjadi task** sesuai batas unit task di PROTOCOL bagian 2.
4. **Tentukan dependensi.** Task migration mendahului repository. Repository mendahului service. Service mendahului handler. Test mengikuti layer yang diujinya.
5. **Isi tiap task** dengan field di PROTOCOL bagian 3.
6. **Susun `tasks.md`** urut dependensi, lalu tandai task yang bisa dikerjakan paralel.
7. **Cek mekanis** (lihat bagian berikutnya), lalu laporkan.

## Kriteria selesai

Diambil dari kontrak, bukan dikarang:
- Setiap status code 2XX dan non-2XX di operation punya satu kriteria.
- Setiap ID string di operation punya satu kriteria untuk kondisinya.
- Setiap AC yang dipetakan ke endpoint punya satu kriteria.

Kriteria ditulis sebagai pernyataan yang bisa diuji, mis. "POST dengan periode terkunci mengembalikan 400 dengan ID string `…`".

## Estimasi

- Dalam jam, dengan dasar satu kalimat (mis. "3 DTO, 1 query dengan filter, 1 TX").
- Estimasi tidak dihitung dari jumlah baris kode.
- Task migration dan test diestimasi terpisah.

## Format `tasks.md`

```markdown
# Tasks — {epic}
kontrak: docs/openapi/{epic}.openapi.yaml v{N}   register: v{N}   tanggal: {YYYY-MM-DD}

## Ringkasan
| Total task | Migration | Endpoint | Paralel-able | Estimasi total |

## Urutan
### T-{epic}-01 — {judul}
- Sumber: E-n, AC-…, R-n, operationId
- Dependensi: {ID | —}
- Lingkup: migration / repository / domain / service / handler / DTO / test
- Kriteria selesai:
  - [ ] …
- Estimasi: {n} jam — {dasar}
```

## Validasi sebelum lapor

- [ ] Setiap operation non-delegated di OAS ada di minimal satu task
- [ ] Setiap task punya sumber (E-n atau AC)
- [ ] Tidak ada dependensi melingkar
- [ ] Setiap perubahan skema di ERD punya task dan didahulukan
- [ ] Setiap task `lintas-service` sudah dikeluarkan
- [ ] Tidak ada kode, SQL, atau detail implementasi di dalam task

## Laporan

```
tasks: {path}
task: {n} (migration {a} · endpoint {b} · test terpisah {c})
operation tercakup: {n}/{total}
lintas-service dikeluarkan: {daftar | tidak ada}
hal yang perlu keputusan: {daftar | tidak ada}
```

## Batas

- Tidak membuat task di JK Work. Integrasi JK Work mengikuti PROTOCOL bagian 7.
- Tidak menulis spec teknis, kode, atau migration.
- Tidak membuka PRD.
