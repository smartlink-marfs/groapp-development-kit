---
name: erd-physical-design
description: Desain ERD fisik PostgreSQL dari register (bukan PRD). Tipe kolom, nullable, PK/FK dengan ON DELETE/UPDATE, UNIQUE dan partial unique, CHECK, enum literal, index dari access pattern, klasifikasi perubahan additive atau breaking, dan format dokumen ERD siap-DDL. Gunakan saat membuat atau mengubah ERD untuk epic.
---

# ERD physical design

Skill ini dijalankan di sesi utama. Aturan fase, gate G2, dan batas ada di [PROTOCOL.md](../../PROTOCOL.md). Sumber kebutuhan adalah `register.md` dan `register-*.md`, bukan PRD.

## Prinsip

- Berpikir kritis: uji batas entitas, embedded vs referenced, tabel vs kolom turunan, dan dampak pertumbuhan data. Setiap keputusan non-trivial punya alasan satu kalimat.
- Ambiguitas dicatat sebagai celah, bukan ditebak.
- **Kepemilikan:** entitas dimiliki satu service. Data milik service lain menjadi soft-ref berupa kolom UUID tanpa FK dan tanpa tabel.
- **Database per service.** Redis bersifat ephemeral: wajib TTL, tidak masuk ERD, dicatat di bagian Storage Decision.
- **Batas ERD vs spec.** ERD hanya memuat hal yang membentuk skema: kolom, tipe, constraint, index, enum, dan kebutuhan engine yang memengaruhi DDL. Aturan aplikasi (overlap rentang, urutan pembatalan, batas kalender, satu proses per hari) dan protokol koordinasi (lock, jalur posting) tidak ditulis di ERD; itu masuk spec implementasi. Yang ditulis di ERD hanya dampaknya ke skema, misalnya kolom `business_date` tetap ada, cara menghitungnya ada di spec.

## Langkah

### 1. Muat kebutuhan

Baca `register.md` (Scope, Daftar Endpoint, Q dan jawabannya) dan bagian Tabel (T), Rule (R), serta access pattern di tiap `register-*.md`. Kerjakan per entitas.

### 2. Klasifikasi tiap T-n

- `EXISTING`: reuse, cukup didokumentasikan.
- `ADJUSTED`: ada tetapi perlu perubahan.
- `NEW`: belum ada.
- `tanpa-tabel` (agregasi atau turunan): putuskan dihitung saat query, atau perlu tabel atau materialized view. Tulis trade-off-nya.
- `soft-ref`: hanya kolom UUID.

Verifikasi status register terhadap skema existing di `migrations/erd/*.mmd`. Selisih dilaporkan, tidak diabaikan.

### 3. Desain fisik untuk ADJUSTED dan NEW

Aturan kolom:

- Tipe spesifik: `UUID`, `VARCHAR(n)`, `TEXT`, `JSONB`, `TIMESTAMPTZ`, `NUMERIC(p,s)` untuk uang.
- Nullable eksplisit.
- Setiap FK punya `ON DELETE` dan `ON UPDATE` eksplisit.
- `UNIQUE` dicatat. Untuk soft-delete, gunakan partial unique `WHERE deleted_at IS NULL`.
- `CHECK` untuk aturan nilai yang bisa diturunkan dari register.
- Enum memakai nilai **persis** dari register/PRD. Nilai ini akan ditiru OpenAPI, jadi tidak boleh diubah.
- Junction table untuk M:N.
- Partisi hanya jika volume register menuntut.

Aturan index:

- Setiap index berasal dari access pattern di register (filter, sort, join, volume). Tulis alasannya.
- Tidak ada index tanpa query yang memakainya.
- Jenis index (B-tree, GIN, GiST, BRIN) mengikuti kebutuhan query.

### 4. Klasifikasi perubahan

- **Additive** (aman): CREATE TABLE, ADD COLUMN, ADD INDEX.
- **Breaking**: DROP, RENAME, ubah tipe, DROP TABLE.

Setiap perubahan ADJUSTED harus diberi label additive atau breaking. Breaking dieskalasi ke user.

### 5. Tulis dokumen ERD

Satu dokumen per service di `migrations/erd-output/{epic}/{svc}.md`. Dokumen ini berisi **delta epic**: hanya entitas NEW, ADJUSTED, dan EXISTING yang relevan. Kondisi lengkap ada di master `.mmd`. Format mengikuti `migrations/refrences/output.md`, dengan urutan seksi yang sama.

Seksi wajib (nomor sama dengan template):

1. **Entity Analysis**: tiap entitas dengan Source Feature, Classification, Owning Service, Ownership Justification, dan Category (EXISTING, ADJUSTED, NEW).
2. **Adjustment Report**: hanya ADJUSTED. Existing Condition, Requirement from PRD, Changes (`+`, `~`, `-` dengan label additive atau breaking), dan Risk Notes.
3. **New Entity Specification**: hanya NEW. Description (peran dalam domain), tabel Attributes (Column, Type, Nullable, Default, Notes, Deskripsi), Application invariants bila ada, dan Relations. Kolom Notes hanya anotasi teknis; makna bisnis ditulis di kolom Deskripsi.
4. **ERD Delta Diagram**: mermaid `erDiagram` berisi entitas NEW dan ADJUSTED, ditambah EXISTING yang berelasi langsung. Label `[new]` atau `[modified]`. Diagram ini wajib karena dipakai saat review dengan BE spesialis. Tidak menggantikan master `.mmd`.
5. **Data Dictionary**: hanya ADJUSTED, kolom yang berubah atau ditambah, dengan makna bisnis.
6. **Index Plan**: hanya index baru atau yang berubah, dengan alasan dari access pattern register.
7. **Constraint List**: hanya constraint baru atau yang berubah.
8. **Storage Decision**: hanya ADJUSTED dan NEW. PostgreSQL, Redis (dengan TTL), NoSQL, atau StarRocks.

Tambahan di luar template yang tetap dipertahankan:
- Ringkasan delta di awal dokumen: jumlah NEW, ADJUSTED, EXISTING, dan soft-ref.
- Enum ditulis di dua tempat, dengan nilai yang sama persis:
  - Tabel Attributes: di kolom Notes, misalnya `CHECK IN ('PROFIT','LOSS','NEUTRAL')`.
  - Constraint List: sebagai baris CHECK, format `| tabel | CHECK | kolom IN ('A','B') | keterangan |`. Nilai di antara tanda kutip tunggal, dan urutannya sama dengan `enum:` di OpenAPI.
  - Enum yang diekspos API harus punya baris CHECK ini. Enum yang tidak diekspos API tetap ditulis, tidak perlu penanda khusus.
  - Baris CHECK yang ditandai `Breaking` atau `Additive` di keterangan adalah catatan perubahan. Nilai final diambil dari baris yang tidak punya penanda itu.

Seksi opsional, hanya ditulis bila epic memakai teknologi itu:

9. **StarRocks OLAP Physical Design**: hanya bila epic memakai StarRocks.
10. **CDC Pipeline Design**: hanya bila epic memakai CDC.

Seksi wajib yang tidak berlaku ditulis `N/A — alasan`, tidak dihapus diam-diam. Seksi opsional yang tidak dipakai tidak ditulis sama sekali.

Tidak ada seksi contoh data (Gantt atau sample), karena itu bukan keputusan ERD.

### 6. Perbarui master

Perbarui `migrations/erd/{svc}.mmd`:

- Tambah NEW, sesuaikan ADJUSTED, pertahankan EXISTING.
- Beri komentar kategori dan label `[new]` atau `[modified]`.
- Operasi harus idempoten. Menjalankan ulang tidak boleh menggandakan entitas.
- Jangan menghapus entitas existing.

### 7. Validasi diri (wajib sebelum lapor)

- [ ] Setiap kolom bertipe spesifik; setiap FK punya ON DELETE/UPDATE
- [ ] Setiap access pattern register punya jalur akses (index, sort, partisi, MV) atau alasan tidak perlu
- [ ] Setiap enum punya nilai final dan literal tercantum
- [ ] Setiap UNIQUE tercatat (OpenAPI akan memetakannya ke error duplicate)
- [ ] Tidak ada entitas milik dua service; soft-ref tanpa FK
- [ ] Setiap perubahan ADJUSTED diberi label additive atau breaking
- [ ] Redis: TTL dan invalidasi didefinisikan
- [ ] Master `.mmd` valid sintaks `erDiagram` dan tidak menghapus entitas existing

## Mode patch

Dipakai saat OpenAPI menemukan celah ERD (`erd-gaps`). Langkah:

1. Baca semua baris gap. Deduplikasi, karena dua penulis bisa meminta hal yang sama atau bertabrakan.
2. Putuskan tiap baris: **ditambah** (hanya additive), **diturunkan** (bisa dihitung dari kolom lain; tulis kolom sumber dan rumusnya), atau **dieskalasi** (butuh breaking change atau keputusan produk).
3. Beri alasan satu kalimat per keputusan.
4. Jangan menyentuh bagian ERD di luar yang diminta gap.

## Laporan ke user

Maksimal sekitar 14 baris, tanpa isi ERD:

- File yang ditulis dan apakah master berubah
- Jumlah NEW, ADJUSTED, EXISTING, soft-ref
- Perubahan breaking (atau "tidak ada")
- Selisih dengan status register
- Keputusan per gap (mode patch)
- Kebutuhan yang tidak bisa dipenuhi dari register

## Batas

- Tidak membaca PRD.
- Tidak menulis SQL migration. Itu skill `ddl-generation`.
- Tidak git add, commit, atau push.
- Tidak menjalankan `git submodule update`.
