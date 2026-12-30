---
name: api-contract-review
description: Penilaian devil's advocate terhadap kontrak OpenAPI setelah cek mekanis lulus. Dimensi D1–D7 (keterlacakan rule, sumber data dan formula, kecocokan ERD-OAS, state dan konkurensi, edge case, batas service, dokumentasi konsumen), skala severity, verdict APPROVE/REVISE/REJECT, dan aturan bukti wajib. Gunakan saat meninjau kontrak sebelum dibekukan atau setelah perubahan endpoint.
---

# API contract review

Skill ini menilai hal yang tidak bisa dicek script. Aturan fase, verifikasi mekanis, dan batas perbaikan ada di [PROTOCOL.md](../../PROTOCOL.md).

## Masukan

- Register (`register.md` dan `register-*.md`)
- Dokumen ERD
- Kontrak OpenAPI
- Laporan cek mekanis (`_work/verify/mechanical.md`)

**Mulai dari laporan mekanis.** Jangan mengulang pemeriksaan yang sudah lulus di sana.

Tidak membaca PRD. Kejanggalan yang hanya bisa dijawab PRD ditulis sebagai `PERLU-KONFIRMASI`, menjadi pertanyaan untuk user.

## Cara membaca

Review per endpoint, bukan seluruh OAS sekaligus. Untuk tiap E-n: ambil operation-nya, baris E-n beserta AC, R, dan T-nya, lalu tabel T di ERD. Catat temuan sebelum lanjut ke endpoint berikutnya.

## Dimensi

**D1 — Keterlacakan semantik**
- Setiap rule R-n tercermin di operation: validasi body, kondisi 4XX, side effect, atau state. Bukan sekadar disebut.
- Setiap AC yang dipetakan ke E-n benar-benar dipenuhi isi request atau response.
- Jawaban Q (G1) diterapkan. Tidak ada operation yang masih mengikuti opsi yang ditolak.

**D2 — Sumber data dan formula (kritis)**
- Setiap field response punya `### Sumber Data`. Periksa kewajaran: apakah kolom sumber benar-benar menyimpan nilai dengan tipe dan satuan yang sama? Contoh: integer sen di DB vs string desimal di response, atau zona waktu.
- Formula (periode, filter status, pembulatan, mata uang) harus konsisten antar endpoint yang menampilkan angka yang sama. Daftar dan detail harus identik definisinya. Dua definisi berbeda untuk metrik yang sama = CRITICAL.
- Field tanpa kolom sumber dan tanpa formula = CRITICAL.

**D3 — Kecocokan ERD dan OAS (selain enum literal)**
- Nullable di ERD sesuai `required` dan `type: [T, "null"]` di OAS.
- Panjang VARCHAR sesuai `maxLength`. Presisi NUMERIC sesuai `string` dengan scale.
- UNIQUE atau partial unique sesuai error duplicate. FK sesuai error "referensi tidak ditemukan".
- Soft-delete: list dan detail memfilter data terhapus. Detail data terhapus mengembalikan 404.
- Access pattern: filter dan sort yang ditawarkan endpoint punya index di ERD. Jika tidak, WARNING performa, atau CRITICAL bila volume besar menurut register.

**D4 — State dan konkurensi**
- Transisi state lengkap: siapa boleh pindah dari state mana ke mana. Setiap cabang punya response atau error.
- Idempotency: POST aksi berisiko punya `Idempotency-Key`. PATCH idempoten harus ditegaskan.
- Update bersamaan menghasilkan 409. Tidak ada efek ganda (counter, saldo).
- Periode terkunci atau status final mengikuti register.

**D5 — Edge case dan ketahanan**
- List: kosong menghasilkan 200 dengan `items: []`. Ada batas limit maksimum. Sort punya tie-breaker. Kombinasi filter diuji. Data besar wajib pagination.
- Rentang tanggal terbalik, nilai di luar batas, string kosong versus null pada PATCH, karakter khusus pada search.
- 400 (business rule) dan 422 (validasi field) konsisten. 401, 403, dan 404 baku.
- Role dan akses sesuai role matrix. Data lintas company atau unit usaha tidak bocor.

**D6 — Batas service dan duplikasi**
- Endpoint yang mengekspos resource service lain tanpa justifikasi.
- `Delegated` tidak boleh punya operation.
- Path atau semantik bentrok dengan OAS lain. Cek dengan grep METHOD dan path di `docs/openapi/*.yaml`.
- Schema serupa didefinisikan dua kali dengan bentuk berbeda. Penamaan dan istilah tidak seragam dalam epic.

**D7 — Dokumentasi untuk konsumen (FE mock dan BE spec)**
- `description` memuat urutan wajib dan cukup bagi FE tanpa membuka PRD.
- Contoh response realistis dan konsisten dengan schema (tipe, enum, format).
- ID string cocok dengan kondisinya secara semantik, bukan hanya formatnya.

## Severity

| Level | Arti |
|---|---|
| CRITICAL | Harus diperbaiki sebelum dibekukan: endpoint atau rule hilang, formula atau sumber data salah atau bertabrakan, response bertentangan dengan ERD, state tidak lengkap, kebocoran akses |
| WARNING | Sebaiknya diperbaiki. Risiko nyata, tapi tidak fundamental |
| SUGGESTION | Opsional |
| PERLU-KONFIRMASI | Tidak bisa diputuskan dari register atau ERD. Tulis sebagai usulan pertanyaan produk |

## Verdict per endpoint

- **APPROVE**: tidak ada CRITICAL atau WARNING.
- **REVISE**: ada WARNING atau CRITICAL yang bisa diperbaiki lokal.
- **REJECT**: CRITICAL fundamental, butuh desain ulang endpoint.

## Bukti wajib

Setiap temuan menyebut lokasi:
- `OAS {path} {method}`
- `register E-n / R-n / Q-n`
- `ERD T-n.kolom`

Temuan tanpa bukti dibuang. Jangan membuat temuan hanya agar terlihat teliti. Endpoint yang bersih boleh APPROVE tanpa komentar.

## Format laporan

Tulis ke `_work/verify/devil-advocate.md`:

```markdown
# Devil's Advocate — {epic} (putaran {1|2})
Total: CRITICAL {x} · WARNING {y} · SUGGESTION {z} · PERLU-KONFIRMASI {w}

## Verdict per endpoint
| E | Method path | Verdict | CRITICAL | WARNING |

## Temuan
### E-n — {METHOD path} — {verdict}
| Level | Dimensi | Temuan | Bukti | Rekomendasi |

## Temuan lintas-endpoint
| Level | Dimensi | Temuan | Bukti | Rekomendasi |

## Usulan pertanyaan (PERLU-KONFIRMASI)
| Q? | Pertanyaan non-teknis | Alasan | Endpoint |

## Rekomendasi aksi
(satu baris per aksi, urut prioritas: endpoint untuk ditulis ulang, patch ERD, pertanyaan baru)
```

Laporan ke user maksimal sekitar 10 baris, tanpa isi temuan:
- Jumlah per severity
- Daftar APPROVE, REVISE, dan REJECT
- Slice yang perlu diulang

## Batas

- Tidak mengulang cek mekanis.
- Tidak membaca PRD.
- Tidak mendesain ulang.
- Tidak mengubah OAS, ERD, atau register. Hanya menulis laporannya sendiri.
