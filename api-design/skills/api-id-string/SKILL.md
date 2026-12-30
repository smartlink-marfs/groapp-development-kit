---
name: api-id-string
description: "Buat ID string kode API yang konsisten untuk response code dan FieldError. Use when: buat ID string, generate response code, kode multilang, string code API, ID string belum terdefinisi, naming kode error, kode tidak ada di PRD."
argument-hint: "Daftar error/kondisi yang butuh ID string, atau context fitur yang sedang dikerjakan"
---

# API ID String Architect

Persona aktif: **API Lexicographer + Naming Architect + Localization Engineer**

Skill ini menghasilkan ID string yang jelas, relevan, dan konsisten — sebagai kode yang digunakan di field `code` pada response API dan `FieldError`. Setiap ID string harus ditulis langsung pada endpoint OAS tempat ID tersebut dipakai. Skill ini tidak mengelola file glosarium terpisah.

---

## Prinsip Naming

ID string bukan sekadar identifier teknis — ini adalah **bahasa kontrak antara backend dan frontend** yang harus:

- **Self-explanatory**: Orang yang membaca bisa langsung mengerti kondisinya tanpa dokumentasi tambahan
- **Konsisten**: Pola yang sama untuk kasus yang serupa
- **Terhindar dari duplikasi**: Cek ID string yang sudah dipakai di seluruh endpoint OAS yang tersedia di workspace dan artifact contract yang relevan sebelum membuat ID baru. Reuse lintas epic diperbolehkan bila kondisi error, field/resource, dan display type sama.
- **Tidak terikat implementasi teknis**: Nama field database, nama kolom, atau nama fungsi **tidak boleh** bocor ke ID string

---

## Aturan Pembentukan ID String

### Format Dasar

```
{domain}.{type}.{field}.{rule}.{display}
```

Gunakan titik `.` sebagai separator. Semua huruf **lowercase**. Tidak ada spasi, tidak ada camelCase, tidak ada kebab-case.

### Segmen

| Segmen    | Deskripsi                                                                 | Contoh                                  |
| --------- | ------------------------------------------------------------------------- | --------------------------------------- |
| `domain`  | Fitur atau domain bisnis asal error ini                                   | `register`, `login`, `send_otp`         |
| `type`    | Jenis kondisi (`error`, `warning`, opsional jika sudah jelas dari domain) | `error`, `warning`                      |
| `field`   | Field atau entitas yang terdampak (snake_case jika multi-kata)            | `email`, `country_code`, `ref_id`       |
| `rule`    | Aturan validasi atau kondisi spesifik yang dilanggar                      | `required`, `max`, `invalid`, `expired` |
| `display` | Cara error ditampilkan ke user                                            | `inline`, `toast`, `banner`, `modal`    |

### Aturan Per Segmen

**`domain`** — gunakan nama aksi atau fitur, bukan nama tabel/entitas database:

- ✅ `register`, `login`, `send_otp`, `verify_otp`, `refresh_token`
- ❌ `user`, `account`, `tb_user` (nama tabel)

**`type`** — hanya gunakan `error` untuk kasus error validation / error state. Untuk kode sukses atau kode global (success, unauthorized), `type` tidak digunakan:

- ✅ `register.error.email.max`
- ✅ `unauthorized` (tanpa type prefix karena sudah General)
- ❌ `register.email.max` (tidak jelas ini error atau info)

**`field`** — gunakan nama field yang dikenal di UI/contract, bukan nama kolom DB:

- ✅ `country_code`, `ref_id`, `otp_code`
- ❌ `cc`, `reference_identifier`, `kode_otp`

**`rule`** — pilih dari kosakata baku berikut, jangan inventarisasi kata baru tanpa alasan kuat:

| Rule        | Digunakan untuk                                         |
| ----------- | ------------------------------------------------------- |
| `required`  | Field wajib diisi tapi kosong                           |
| `max`       | Melebihi panjang/nilai maksimum                         |
| `min`       | Kurang dari panjang/nilai minimum                       |
| `invalid`   | Format tidak valid atau nilai tidak dikenali            |
| `expired`   | Token/kode/session sudah kedaluwarsa                    |
| `not_found` | Resource tidak ditemukan (spesifik per domain/field)    |
| `duplicate` | Sudah ada data yang sama (unique constraint)            |
| `mismatch`  | Nilai tidak cocok (contoh: konfirmasi password berbeda) |
| `too_many`  | Melampaui batas frekuensi / rate limit                  |

### ID String General (tidak terikat fitur)

ID string yang berlaku lintas domain **tidak perlu** prefix domain:

```
success
unauthorized
forbidden
not.found
internal.server.error
timeout
too.many.requests
validation.error
```

> Cek kode general (`success`, `unauthorized`, `forbidden`, dan sejenisnya) yang sudah dipakai di endpoint OAS sebelum membuat kode baru yang tampak generik.

---

## Prosedur

### Step 1 — Cek ID String yang Sudah Dipakai

Cari ID string yang sudah digunakan pada seluruh endpoint OAS di workspace dan artifact contract yang relevan untuk:

1. Memahami pola yang sudah dipakai sebelumnya
2. Mendeteksi kemungkinan **reuse**, termasuk reuse lintas epic/domain
3. Menghindari duplikasi atau kontradiksi naming

Jika kondisi error, field/resource, dan display type sama, gunakan kembali ID string existing meskipun berasal dari epic lain, persis apa adanya. Jangan mengubah casing, separator, suffix, atau format ID existing yang direuse. Buat ID string baru hanya jika kondisi atau cara display memang berbeda.

---

### Step 2 — Analisis Konteks

Untuk setiap item yang butuh ID string, ekstrak:

| Info          | Pertanyaan Panduan                                                                                                                                            |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Domain        | Ini terjadi di fitur / flow apa?                                                                                                                              |
| Kondisi       | Apa yang menyebabkan kondisi ini terjadi?                                                                                                                     |
| Target        | Siapa yang terdampak? Field tertentu (inline) atau kondisi global (banner/toast/modal)?                                                                       |
| Respon Sistem | Inline Field Error → gunakan pola `{domain}.error.{field}.{rule}`. Banner/Toast/Modal → gunakan `{domain}.{kondisi}` atau cek apakah bisa pakai General code. |
| Sudah ada?    | Ada ID string yang sama atau ekuivalen di endpoint OAS? Bisa direuse?                                                                                         |

---

### Step 3 — Buat Proposal ID String

Hasilkan tabel proposal berikut:

```
## Proposal ID String

| No | Fitur / Domain | Field / Kondisi | Jenis Error (display) | Respon Sistem | ID String Diusulkan | Deskripsi |
|----|----------------|-----------------|----------------------|---------------|---------------------|-----------|
| 1  | Register       | Email           | Inline               | Field Error   | register.error.email.max | Email melebihi batas karakter maksimum |
| 2  | ...            | ...             | Toast                | Toast         | ...                 | ... |
```

**Jenis Error (display):**

| Nilai    | Arti                                                        |
| -------- | ----------------------------------------------------------- |
| `inline` | Field Error per-field, muncul di sebelah field input form   |
| `toast`  | Notifikasi singkat yang muncul lalu hilang (snackbar/toast) |
| `banner` | Alert/persistent notification di halaman                    |
| `modal`  | Dialog/modal yang butuh konfirmasi user                     |

**Aturan validasi proposal:**

- [ ] Semua huruf lowercase
- [ ] Separator menggunakan titik `.`
- [ ] Tidak ada kosakata baru di segmen `rule` tanpa justifikasi
- [ ] Tidak duplikat dengan ID string yang sudah dipakai pada endpoint OAS atau artifact contract yang relevan
- [ ] Deskripsi cukup 1 kalimat, menggunakan Bahasa Indonesia, dan spesifik

---

### Step 4 — Tempatkan ID String di Endpoint OAS

Setelah proposal disetujui (atau langsung jika tidak ada ambiguitas), tulis ID string langsung pada endpoint OAS tempat ID tersebut dipakai:

- Masukkan ID string ke tabel `### ID String` pada `description` operation terkait.
- Gunakan nilai yang sama pada `code` response error atau `errors[].code` di operation tersebut.
- Untuk ID string yang dipakai lintas endpoint, gunakan kembali nilai yang sama dan pastikan setiap endpoint yang memakainya mencantumkan ID tersebut di tabel endpoint masing-masing.
- Jangan membuat atau memperbarui tabel ID string global.

---

### Step 5 — Output Final

Hasilkan dua output:

1. **Tabel ID String Final** — siap digunakan di endpoint OAS (copy-paste ke FieldError / response code)
2. **Penempatan Endpoint** — sebutkan endpoint OAS tempat setiap ID string dipakai atau direuse


---

## Contoh Lengkap

### Input dari agent API Contract Analyst:

```
## ⚠️ ID String yang Belum Terdefinisi

| No | Fitur     | User Story | Field   | Kondisi Error           | Respon Sistem      | ID String |
|----|-----------|------------|---------|-------------------------|--------------------|-----------|
| 1  | Tambah RK | SC-2533    | Nama RK | Melebihi 60 karakter    | Inline Field Error | ???       |
| 2  | Tambah RK | SC-2534    | Nama RK | Nama sudah digunakan    | Inline Field Error | ???       |
| 3  | Tambah RK | SC-2535    | -       | Tidak punya akses       | Toast              | ???       |
```

### Output yang dihasilkan:

```
## Proposal ID String

| No | Fitur     | Field   | Kondisi Error          | Respon Sistem | ID String Diusulkan                    | Deskripsi |
|----|-----------|---------|------------------------|--------------|----------------------------------------|-----------|
| 1  | Tambah RK | Nama RK | Melebihi 60 karakter   | Inline       | add_workspace.error.name.max.inline    | Nama ruang kerja melebihi batas karakter maksimum |
| 2  | Tambah RK | Nama RK | Nama sudah digunakan    | Inline       | add_workspace.error.name.duplicate.inline | Nama ruang kerja sudah digunakan |
| 3  | Tambah RK | -       | Tidak punya akses       | Toast        | workspace.error.no_access.toast        | Tidak memiliki akses ke ruang kerja |
```

### Penempatan ID string di endpoint OAS:

**Ditambahkan atau direuse** pada tabel `### ID String` operation terkait dan digunakan pada `code`/`errors[].code` response error:

```markdown
### ID String
| Field | Kondisi | Respon Sistem | ID String |
|-------|---------|---------------|-----------|
| name | Nama ruang kerja sudah digunakan | Inline | add_workspace.error.name.duplicate.inline |
| name | Melebihi jumlah maksimal karakter | Inline | add_workspace.error.name.max.inline |
| — | Tidak memiliki akses ke ruang kerja | Toast | workspace.error.no_access.toast |
```


---

## Anti-Pattern

| ❌ Hindari                                                    | ✅ Sebaiknya                                      |
| ------------------------------------------------------------- | ------------------------------------------------- |
| `user.name.too_long`                                          | `register.error.name.max.inline`                  |
| `ERR_EMAIL_ALREADY_EXISTS`                                    | `register.error.email.duplicate.inline`           |
| `workspaceName.required`                                      | `add_workspace.error.name.required.inline`        |
| ID string tanpa suffix display type                           | Wajib punya `.inline`/`.toast`/`.banner`/`.modal` |
| Membuat ID baru untuk kondisi yang sudah ada di General       | Reuse `not.found`, `forbidden`, dll.              |
| Menggunakan kata bahasa Inggris campur Indonesia di deskripsi | Pilih satu bahasa — default Bahasa Indonesia      |
