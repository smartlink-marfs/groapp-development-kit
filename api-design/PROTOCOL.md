# API design — protokol

Protokol tunggal untuk fase design: dari register (hasil analisa PRD) sampai kontrak OpenAPI dibekukan. Aturan hanya ditulis di sini. Skill, agent, dan adapter runner merujuk ke dokumen ini dan tidak menyalin aturan.

> Status: kerangka. Bagian ditulis satu per satu.

## 1. Ruang lingkup

Mencakup dari PRD sampai kontrak OpenAPI dibekukan:

- **Input:** PRD satu epic, jawaban Q (opsional, dari analisa PRD sebelumnya).
- **Output:** `register.md`, dokumen ERD siap-DDL dan master `.mmd`, SQL migration, file OpenAPI gabungan, dan laporan verifikasi.
- **Repo:** satu repo service primary. Entitas atau endpoint milik service lain ditandai `lintas-service` dan tidak ditulis di sini.
- **Di luar cakupan:** spec implementasi dan task breakdown (`api-tasks/`), implementasi kode, smoke test, dan integrasi FE.

## 2. Urutan fase dan gate

Draf (belum disetujui):

| # | Fase | Keluaran | Gate |
|---|---|---|---|
| 0 | Preflight | `status.md`, folder `_work/` | — |
| 1 | Intake | `register.md` + `register-{fitur}.md` | — |
| G1 | Jawab Q | Jawaban Q tertulis di `register.md` (satu file) | User menjawab semua Q blocking |
| 2a | ERD | File ERD, master `.mmd` (subagen, skill `erd-physical-design`) | — |
| 2b | Cek mekanis ERD | `_work/verify/erd-mechanical.md` | — (gagal = ERD diperbaiki sebelum lanjut) |
| 2c | OpenAPI | File OpenAPI satu file per epic (subagen, skill `openapi-authoring`, dibaca dari ERD di disk) | — |
| 3 | Verifikasi | `mechanical.md`, `devil-advocate.md` | — |
| G2 | Review ERD + OpenAPI bersama | Satu paket review | User menyetujui ERD dan kontrak sekaligus, kontrak dibekukan |
| 4 | DDL | SQL migration dari ERD yang sudah beku | — |

Dasar keputusan: ERD dan OpenAPI direview bersama supaya perubahan ERD tidak tertahan di gate OpenAPI setelah kontrak ditulis. Pertanyaan (Q) ditampung dalam satu file (`register.md`), bukan file terpisah.

Alur fase 2 berjalan tanpa berhenti di antara 2a, 2b, dan 2c. Kontrol manusia hanya di G2. Akibatnya:
- ERD selesai dan lolos cek mekanis sebelum OpenAPI dimulai. OpenAPI tidak pernah ditulis di atas ERD yang rusak.
- OpenAPI dikerjakan serial setelah ERD, karena membaca ERD dari disk. Paralel hanya dipakai untuk mode fragmen (bagian 3a).
- Setiap tahap (ERD, OpenAPI) dijalankan sebagai subagen dengan konteks segar. Orkestrator hanya menyimpan path dan verdict, tidak isi ERD atau OpenAPI.
- Jika OpenAPI menemukan celah ERD, ERD diperbarui lalu cek mekanis ERD dijalankan ulang sebelum OpenAPI melanjutkan bagian itu.

DDL ditempatkan setelah G2 (dari ERD beku).

## 3. Artefak dan lokasi

| Lokasi | Isi | Sifat |
|---|---|---|
| `specs/{epic}/register.md`, `register-{fitur}.md` | Isi epic: AC, endpoint, tabel, rule, Q | Kekal |
| `specs/{epic}/status.md` | Proses: fase aktif, keputusan, riwayat revisi | Kekal, kecil |
| `specs/{epic}/_work/` | `prd-ids.txt`, `oas-fragments/` (hanya mode fragmen), `erd-gaps/`, `verify/` | Sementara, bisa dibuat ulang |
| `migrations/erd-output/{epic}/{svc}.md` | Dokumen ERD siap-DDL | Kekal (submodule DDL) |
| `migrations/erd/{svc}.mmd` | Master ERD | Kekal (submodule DDL) |
| `docs/openapi/{epic}.openapi.yaml` | Kontrak OpenAPI hasil gabungan | Kekal |

Aturan:
- `register.md` adalah isi, `status.md` adalah proses. Jangan menyalin isi register ke status.
- Tidak ada file kekal yang merujuk ke `_work/`, dan tidak ada agent hilir yang membacanya.
- File di submodule DDL di-commit oleh user di repo DDL, bukan oleh kit.

## 3a. Mode penulisan OpenAPI

Default: **satu file per epic**, ditulis serial oleh satu subagen OpenAPI, bertahap per kelompok endpoint dengan Edit ke `docs/openapi/{epic}.openapi.yaml`. Subagen ini dimulai setelah ERD lolos cek mekanis (bagian 2b). Tidak perlu fragmen dan tidak perlu merge.

Alasan default ini:
- User mereview satu file gabungan di G2, bukan fragmen.
- Mengikuti aturan file besar di CLAUDE.md: tulis per bagian, validasi di akhir, jangan tulis ulang seluruh file untuk mengubah satu bagian.
- Tidak butuh script penggabungan di jalur default.

Mode **fragmen** dipakai hanya bila epic besar dan paralel benar-benar diperlukan:
- Tiap kelompok ditulis ke `specs/{epic}/_work/oas-fragments/{kelompok}.yaml` oleh agent `openapi-writer` (paralel), dengan mode fragmen yang sama.
- Fragmen digabung dengan `tools/oas_assemble.py merge` menjadi `docs/openapi/{epic}.openapi.yaml`.
- Setiap fragmen hanya boleh punya `tags`, `paths`, dan `components.schemas`. Parameter dan response bersama diambil dari header (`--header`), bukan didefinisikan di fragmen.
- Nama schema diawali nama kelompok, supaya merge tidak bentrok. Bentrok tetap dideteksi dan menghentikan merge.

Dalam kedua mode, file akhir diperiksa dengan `tools/oas_assemble.py check <file> --lint` (memanggil `npx @redocly/cli lint`), lalu di G2 hanya file gabungan yang direview.

Pemilihan mode dicatat di `status.md` pada fase 2.

## 4. Aturan sumber kebenaran

Urutan prioritas sumber setelah intake:

1. **Register** (`register.md` + `register-{fitur}.md`): sumber tunggal untuk endpoint, field, rule, dan Q yang sudah dijawab.
2. **ERD** (dokumen siap-DDL): sumber untuk tipe, nullable, UNIQUE, FK, dan enum literal.
3. **OpenAPI** (setelah dibekukan): sumber kontrak untuk fase hilir.
4. **Constitution** (`docs/openapi/api-contract-constitution.md`): konvensi path dan penamaan.

Aturan:
- **PRD hanya dibaca oleh fase intake.** Fase hilir tidak membuka PRD. Pertanyaan yang hanya bisa dijawab PRD menjadi Q.
- **Konflik antar sumber tidak diputuskan sendiri.** Tandai `[KONFLIK SUMBER: …]` di artefak terkait dan laporkan.
- **Tidak menebak.** Kolom, field, atau aturan yang tidak ada di sumber menjadi `erd-gap` atau `register-gap`, bukan karangan.
- **Enum = nilai literal dari ERD.** Tidak ada nilai kustom di OpenAPI.

## 5. Aturan gate

**G1 — jawab Q (sebelum fase ERD dan OpenAPI):**
- Semua Q ditampilkan sekaligus, tidak dibatching. Urutan: `Blocking: ya` lebih dulu.
- Jawaban (termasuk "pakai safe default") ditulis ke `register.md` lewat mode revisi intake.
- Q `Blocking: ya` yang belum terjawab menghentikan fase berikutnya.
- Q non-blocking boleh memakai safe default, dan default itu dicatat.

**G2 — review ERD dan OpenAPI bersama (satu gate):**
- Satu paket review berisi ERD, OpenAPI, ringkasan verifikasi, dan daftar celah ERD yang terjadi beserta keputusannya.
- User menyetujui sekaligus. Alasan: perubahan ERD tidak boleh ditemukan setelah OpenAPI selesai ditulis.
- Setelah disetujui, kontrak dibekukan dengan label versi (mis. `kontrak dibekukan v1`).

**Setelah G2:** perubahan kontrak adalah change request, lewat bagian 8.

DDL (bagian 10) dibuat setelah G2 dari ERD yang sudah beku.

## 6. Aturan kerja (konteks dan tulis)

- **Disk adalah memori.** Setiap perubahan state ditulis ke `status.md` sebelum lanjut, supaya sesi yang di-compact atau dibuka ulang tetap aman.
- **Status berisi penunjuk, bukan isi.** Maksimal sekitar 80 baris: fase, catatan satu baris, keputusan celah ERD, riwayat revisi, ringkasan verifikasi.
- **Laporan subagent pendek** (sekitar 12 baris): path, angka, verdict. Analisa panjang ditulis ke file, lalu laporannya menunjuk ke file itu.
- **Subagent baru untuk setiap tugas.** Tidak melanjutkan subagent lama lewat pesan.
- **Tulis per bagian.** Dokumen besar ditulis bertahap per bagian, dengan maksimal sekitar 5–8k token per tulis.
- **Paralel hanya untuk unit yang independen**, misalnya OpenAPI per kelompok endpoint, dan hanya bila mode fragmen dipilih. ERD dan OpenAPI tidak pernah paralel. Tanpa team persisten.
- **Anjuran `/compact`** setelah G1 dan G2, karena semua state sudah ada di disk.

## 7. Eskalasi dan batas

Dilarang tanpa izin eksplisit user:
- `git commit`, `git push`, `git reset`, `git submodule update` (kecuali satu kali di preflight, dengan persetujuan user).
- Menulis di luar folder yang tercantum di bagian 3, termasuk repo service lain dan repo DDL di luar submodule `migrations/`.
- Melanjutkan fase berikutnya dengan Q `Blocking: ya` yang belum terjawab.

Batas perbaikan:
- Verifikasi dan perbaikan maksimal **1 putaran**. Sisa temuan menjadi pertanyaan ke user, bukan loop otomatis.
- Konflik sumber, breaking change, atau keputusan produk selalu dieskalasi ke user.

## 8. Revisi

Feedback PO/UX bisa datang sebelum maupun sesudah G2. Perubahan visual murni tidak menyentuh register.

**Sebelum G2:** slice yang belum selesai cukup mengikuti register terbaru.

**Sesudah G2 (change request):**
1. Intake dijalankan dalam mode revisi: menambah baris dengan ID baru, menandai `rev: vN` dan `dibuang`, mencatat riwayat. Tidak menimpa.
2. Slice terdampak ditentukan dari laporan intake. Hanya slice itu yang diulang: ERD patch bila tabel berubah, OpenAPI untuk kelompok terdampak, lalu verifikasi untuk slice itu.
3. Riwayat revisi dicatat di `status.md`.
4. FE diberi tahu untuk sinkronisasi ulang kontrak.

Perubahan yang menyentuh data (field, rule, enum, endpoint) selalu dianggap change request, bukan perubahan visual.

## 9. Verifikasi

Verifikasi dibagi dua:

**Cek mekanis ERD (sebelum OpenAPI, bagian 2b):** dijalankan dengan `tools/oas_assemble.py` atau pemeriksa ERD, hasilnya ditulis ke `_work/verify/erd-mechanical.md`.
- Dokumen ERD punya 10 seksi wajib (seksi 9 dan 10 opsional), dan Constraint List ada.
- Setiap enum di Constraint List berbentuk `CHECK IN (...)` yang terbaca oleh parser.
- Tidak ada kolom yang dirujuk Index Plan atau Constraint List tanpa ada di Data Dictionary.

**Mekanis (tanpa penilaian):** dijalankan dengan skrip atau lint, hasilnya ditulis ke `_work/verify/mechanical.md`.
- `redocly lint` berhasil parse (exit 0). Warning gaya tidak menghentikan proses. Belum ada standar penulisan lint; yang dinilai adalah kelengkapan dan ketepatan endpoint.
- Tepat satu `paths:` dan satu `components:`; tidak ada `$ref` dangling; semua tag dideklarasikan.
- Setiap ID PRD yang harus tercakup ada di register.
- Setiap endpoint `E-n` non-delegated ada sebagai operation di OpenAPI, dan sebaliknya.
- Setiap enum di OpenAPI sama persis dengan ERD, termasuk urutan nilai. Nilai diambil dari baris CHECK `IN (...)` di Constraint List ERD. Dicek dengan `tools/oas_assemble.py check --erd`. Format diatur di skill `erd-physical-design`.
- **Enum tidak sesuai pada data lama:** tidak dibuat ketat. Ketidaksesuaian dilaporkan ke user sebagai informasi, lalu user yang memilih tindak lanjutnya.
- Setiap kolom UNIQUE di ERD punya ID string duplicate di OpenAPI.
- Suffix ID string valid (`.inline`, `.toast`, `.banner`, `.modal`), tidak ada duplikat.
- Setiap response 2XX punya `examples` (plural); tidak ada `nullable: true`.

**Penilaian (devil's advocate, sekali):** dijalankan setelah mekanis lulus. Hasilnya ditulis ke `_work/verify/devil-advocate.md` dengan verdict per endpoint: APPROVE, REVISE, atau REJECT. Dimensi pemeriksaan dan skala severity ada di skill `api-contract-review`.

Aturan:
- CRITICAL atau REJECT: diperbaiki pada slice terkait, lalu verifikasi ulang hanya untuk slice itu. Maksimal 1 putaran.
- WARNING: tampil di G2, user yang memutuskan.
- Ringkasan verdict satu baris per cek masuk ke `status.md`.

## 10. DDL (SQL migration)

- DDL dibuat dari dokumen ERD yang sudah beku, memakai skill `ddl-generation`.
- Perubahan additive (CREATE TABLE, ADD COLUMN, ADD INDEX) boleh langsung. Perubahan breaking (DROP, RENAME, ubah tipe) wajib persetujuan user.
- Pola expand-then-contract untuk perubahan yang butuh dua tahap.
- Output ditulis ke working tree submodule DDL. Tidak di-commit oleh kit.
- Tidak ada eksekusi SQL ke database. Kit hanya menghasilkan file.

DDL dibuat **setelah G2**. Alasan: DDL adalah terjemahan langsung ERD ke query, tidak ada keputusan baru di sana, jadi tidak perlu direview bersama kontrak.
