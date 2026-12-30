# API Contract Constitution

**Version:** 1.1  
**Status:** Normative  
**Scope:** Semua API contract dan OpenAPI YAML di repository ini.

Dokumen ini adalah sumber kebenaran untuk konvensi lintas-contract. Jika aturan di sini berbeda dengan reference skill lama, dokumen ini yang berlaku. Detail endpoint tetap berada di OpenAPI; dokumen markdown epic hanya menjadi index endpoint dan daftar pertanyaan.

---

## 1. Pembagian Artefak

| Artefak | Lokasi | Tanggung jawab |
|---|---|---|
| Contract index | `docs/{epic}/api-contract_{epic}.md` | Inventory endpoint dan `## Daftar Pertanyaan` |
| OpenAPI | `docs/openapi/{epic}.openapi.yaml` | Satu-satunya rumah detail request, response, business rule, side effects, ID string, dan keputusan desain |
| ID string per endpoint | `docs/openapi/{epic}.openapi.yaml` | Tabel `### ID String` pada setiap operation, ditambah nilai pada `code`/`errors[].code` response terkait. Tidak ada glosarium dalam alur API Contract |
| Working notes | `docs/{epic}/contract-working-notes.md` | Log round analyst, architect, devil's advocate, finding, dan keputusan |
| Constitution | `docs/openapi/api-contract-constitution.md` | Konvensi normatif lintas-contract |

Tidak boleh ada detail endpoint lengkap, tabel ID string global, konvensi, atau mock script di contract index. Workflow baru menghasilkan OpenAPI YAML saja; tidak ada Apidog mock script atau aturan trigger mock.

---

## 2. Struktur OpenAPI Wajib

Semua contract menggunakan **OpenAPI 3.1.0**.

Checklist struktur:

- Tepat satu top-level `paths:` dan satu top-level `components:`.
- Tidak ada `$ref` dangling.
- Semua operation yang memiliki `tags:` memakai tag yang dideklarasikan di top-level `tags:`.
- Semua response 2XX memiliki `examples:` plural di Media Type Object.
- Untuk response state-transition, beri named example untuk setiap cabang state yang relevan; untuk endpoint idempotent, sertakan skenario replay bila berlaku.
- Gunakan `type: [T, "null"]` untuk nilai nullable; jangan gunakan `nullable: true`.
- Gunakan `examples` plural pada Schema Object dan Media Type Object; jangan gunakan `example` singular.
- Gunakan bentuk numerik langsung untuk `exclusiveMinimum` dan `exclusiveMaximum` sesuai JSON Schema 2020-12.
- `info.description` hanya memuat: cakupan endpoint, modul/konteks domain, reuse endpoint existing, dan delegasi service lain.
- Jangan menaruh tabel ID string global atau aturan konvensi di `info.description`.

Validasi minimum:

```bash
npx @redocly/cli lint docs/openapi/{epic}.openapi.yaml
```

Target: valid dan 0 warning.

---

## 3. Tag OpenAPI dan Folder Apidog

Top-level OpenAPI `tags` dipakai untuk navigasi folder/domain di Apidog.

- Tag modul dan tag fitur granular **sama-sama diperbolehkan**.
- Tag granular dipakai ketika endpoint memang perlu folder terpisah, misalnya `Journal Tags` dan `Laporan`.
- Setiap tag yang digunakan operation wajib dideklarasikan di top-level `tags:`.
- Jangan membuat tag alias atau variasi ejaan untuk resource yang sama.
- Gunakan satu tag utama per operation bila satu folder sudah cukup; gunakan lebih dari satu hanya bila discoverability lintas domain memang diperlukan.
- Nilai tag harus stabil dan bermakna bagi konsumen API; jangan memakai nama teknis sementara.
- `### Apidog Folder` di `description` operation tetap ditulis sebagai path folder manual: `{epic} / {feature} / {action}`.

Contoh valid:

```yaml
tags:
  - name: Jurnal
  - name: Journal Tags
  - name: Laporan

paths:
  /accounting/v1/journal-tags:
    get:
      tags: [Journal Tags]
```

---

## 4. Path dan Naming

Template path:

```text
/{service-namespace}/v{version}/{resource}/{id}/{subresource}
```

Aturan:

- Service namespace dan version wajib ada, misalnya `/accounting/v1/...`.
- Resource menggunakan noun plural dan path segment `kebab-case` lowercase.
- Jangan memakai verb di path; method HTTP menyatakan aksi.
- Maksimum tiga level nested resource.
- Jangan mengekspos resource milik domain/service lain secara langsung.
- Path parameter di dalam `{}` memakai `camelCase`, misalnya `{journalId}` atau `{tagId}`.
- Query parameter memakai `kebab-case`, misalnya `period-start`, `sort-by`, `transaction-types`.
- Header memakai Pascal-Case. Header custom menggunakan keluarga `X-`, misalnya `X-Company-Id`, `X-User-Timezone`, dan `X-Idempotency-Key`.
- JSON request dan response key memakai `camelCase`.
- Nilai enum body dan response harus persis sama dengan ERD. Jangan mengubah casing, separator, atau tipe enum.
- Field media menggunakan reference ID, misalnya `{field}Id: string`; jangan menggunakan base64 atau multipart kecuali ada keputusan kontrak eksplisit.
- Field nilai currency/monetary/decimal-presisi tinggi (misalnya `amount`, `feeAmount`, `debitAmount`, `creditAmount`, `totalDebit`, `totalCredit`, `runningBalance`, `closingBalance`) wajib bertipe `string`, bukan `number`/`integer`, untuk mempertahankan precision desimal. Nilai dikirim sebagai representasi desimal, misalnya `"5000000"`; format, scale, dan batas validasi harus dijelaskan pada contract endpoint/schema.

---

## 5. Request Contract

Setiap header, path parameter, query parameter, dan body field harus menjelaskan:

- tipe dan format;
- required/optional;
- sumber value bagi consumer;
- validasi, batas panjang, regex, atau enum;
- tujuan field;
- null/empty semantics bila berbeda dari omit;
- conditional logic dan cross-field validation.

Reusable parameter dan response wajib didefinisikan satu kali di `components` lalu dipakai dengan `$ref`. Pengecualian diperbolehkan bila required-nya kondisional, misalnya `X-Idempotency-Key` yang wajib hanya ketika `action=publish`; pengecualian harus dijelaskan di operation.

---

## 6. Response Envelope

### 6.1 Success (2XX)

Response 2XX hanya menggunakan root berikut:

```json
{
  "code": "success",
  "message": "...",
  "data": {}
}
```

- `data` adalah payload utama dan wajib menjadi lokasi pagination.
- Root 2XX tidak boleh memiliki `metadata`, `debug`, atau `errors`.
- Response list kosong tetap memakai `data.items: []`.
- Pagination selalu berada di `data.pagination`, bukan di root dan bukan di `metadata`.

### 6.2 Validation error (422)

```json
{
  "code": "validation.error",
  "message": "There were validation errors",
  "errors": [
    { "field": "email", "code": "register.error.email.duplicate.inline" }
  ]
}
```

`errors[]` hanya digunakan untuk validation error per field. Root 422 tidak boleh memiliki `data`.

### 6.3 Global/business error (4XX/5XX)

```json
{
  "code": "workspace.error.not-found.toast",
  "message": "Ruang kerja tidak ditemukan",
  "metadata": {}
}
```

- Response non-2XX tidak boleh memiliki `data`.
- `metadata` hanya untuk informasi kontekstual tambahan pada error dan bersifat opsional.
- `debug` hanya boleh muncul pada non-production untuk 4XX/5XX.
- `errors[]` tidak boleh muncul pada global/business error.

Kode HTTP umum:

| Skenario | Status | Root `code` |
|---|---:|---|
| Sukses | 200/201 | `success` |
| Bad request | 400 | `bad.request` atau business ID string |
| Unauthorized | 401 | `unauthorized` |
| Forbidden | 403 | `forbidden` |
| Not found | 404 | `not.found` |
| Conflict | 409 | business ID string |
| Validation | 422 | `validation.error` |
| Internal error | 500 | `internal.server.error` |

Status code tambahan hanya boleh ditambahkan bila didukung PRD, handler existing, atau keputusan bisnis yang terdokumentasi.

---

## 7. ID String dan Error Display

Format ID string baru:

```text
{domain}.error.{field}.{rule}.{display}
```

Untuk **ID string baru**, `display` wajib salah satu dari:

- `.inline` — field error di `errors[]`;
- `.toast` — global toast;
- `.banner` — global banner/alert;
- `.modal` — dialog/modal.

ID string existing yang direuse lintas epic digunakan persis apa adanya, termasuk bila legacy ID tersebut belum memiliki suffix display.

Contoh:

- `register.error.email.duplicate.inline`
- `workspace.error.name.required.inline`
- `journal.error.no-access.toast`

Aturan:

- Setiap field error di `errors[]` wajib memiliki ID string `.inline`.
- Global/business error wajib menggunakan suffix display yang sesuai.
- ID string ditulis di tabel ID string pada `description` operation OAS tempat ID tersebut dipakai dan harus sama dengan `code` di example error.
- Sebelum membuat ID string baru, lakukan reuse check lintas seluruh endpoint OAS yang tersedia di workspace. Jika kondisi error dan cara display-nya sama, gunakan ID string existing meskipun endpoint tersebut berasal dari epic/domain lain; jangan membuat ID string baru hanya karena epic berbeda.
- Reuse harus memakai nilai ID string existing **persis apa adanya**. Jangan menambah suffix, mengubah separator, casing, atau menormalisasi format ID existing hanya karena format konvensi ID baru berbeda.
- Contoh: jika endpoint expense menerima `accountId` dan akun tidak ditemukan, lalu epic account sudah menggunakan code `account.not_found` untuk kondisi yang sama, gunakan `account.not_found` persis — jangan membuat `expense.error.account.not_found.toast`.
- Jika kondisi, target field, atau cara display berbeda, buat ID string baru hanya bila memang diperlukan dan dokumentasikan alasannya. Format `{domain}.error.{field}.{rule}.{display}` berlaku untuk ID string baru; ID string existing yang direuse dikecualikan dari migrasi format.
- Jangan membuat konstanta seperti `ERR_EMAIL_EXISTS`, `WORKSPACE_NAME_DUPLICATE`, atau `name_error`.

---

## 8. Idempotency

Untuk operasi yang dapat menimbulkan duplicate side effect atau state transition yang harus aman terhadap retry:

- Gunakan header `X-Idempotency-Key`.
- Nilainya UUID v4 yang dibuat consumer untuk setiap logical submit.
- Deskripsikan operasi yang wajib memakai header tersebut dan kondisi ketika header tidak wajib.
- Replay dengan key yang sama harus dijelaskan pada conditional logic dan example response bila relevan.
- Kontrak harus menjelaskan perilaku duplicate key, termasuk status dan ID string error jika ada.
- Draft save tidak otomatis memerlukan idempotency key kecuali PRD menyatakannya.

---

## 9. Dokumentasi Operation

Urutan minimum `description` setiap operation:

```text
**Label:** New | Modify | Delegated
**Sumber:** US / AC / SC
**Tujuan:** ...
**Pre-requisite:** ...

### Conditional Logic
...

### Side Effects
...

### Keputusan Desain
...

### Apidog Folder
`{epic} / {feature} / {action}`

### ID String
| Field | Kondisi | Respon Sistem | ID String | Sumber |
```

Setiap endpoint harus memiliki:

- justifikasi atau sumber PRD/user story;
- business rule dan state transition;
- request lengkap;
- response untuk setiap unique HTTP status;
- side effects lengkap, termasuk notifikasi, outbound message, audit, job, cache, dan event bila relevan;
- conditional logic dan cross-field validation;
- label `New`, `Modify`, atau `Delegated`;
- Apidog folder.

---

## 10. Contract Index dan Revisi

Contract index epic hanya berisi:

1. judul dan link relatif ke OpenAPI;
2. `## Daftar Endpoint` dengan tepat lima kolom: `No | Method | Path | Label | Status`;
3. `## Daftar Pertanyaan`.

Inventory endpoint harus sinkron 1:1 dengan OpenAPI, kecuali endpoint delegated yang secara eksplisit tidak dimiliki service tersebut.

- **Append:** endpoint baru ditambahkan tanpa menimpa endpoint existing.
- **Modify:** hanya endpoint terdampak yang diubah.
- Setiap revisi endpoint wajib melewati review business-rule dan devil's advocate.
- Endpoint reuse harus direferensikan, bukan diduplikasi.
- Pertanyaan terbuka memakai ID stabil `Q-NNN` dan dicatat di contract index.

---

## 11. Quality Gate Final

Sebelum contract dinyatakan selesai, verifikasi:

- semua endpoint dari PRD/analyst tercakup;
- semua business rule dan state tercermin;
- semua path, naming, tag, dan response envelope konsisten;
- semua enum sama dengan ERD;
- semua ID string valid dan memiliki display suffix;
- semua 2XX memiliki `examples:` plural;
- pagination berada di `data`;
- tidak ada `data` pada response non-2XX;
- tidak ada base64/multipart untuk field media tanpa keputusan eksplisit;
- tidak ada `$ref` dangling atau duplicate top-level key;
- Redocly lint lulus dengan 0 warning;
- `## Daftar Pertanyaan` tersedia di akhir contract index;
- tidak ada mock script dalam deliverable.
