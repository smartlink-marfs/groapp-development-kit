# API tasks — protokol

Protokol untuk memecah kontrak API yang sudah dibekukan menjadi task implementasi. Berjalan setelah `api-design/` selesai (G2). Aturan hanya ditulis di sini.

> Status: draf. Bagian yang belum disetujui ditandai **Terbuka**.

## 1. Ruang lingkup

- **Input:** kontrak beku dari `api-design/` (`docs/openapi/{epic}.openapi.yaml`, `register.md`, dokumen ERD).
- **Output:** `specs/{epic}/tasks.md` berisi daftar task implementasi API, urut dependensi.
- **Di luar cakupan:** spec teknis per EP (`implementation-spec`, lihat bagian 9), implementasi kode, smoke test, dan slicing FE.

## 2. Unit task

Satu task = satu unit implementasi API yang bisa diselesaikan, diuji, dan di-review sendiri. Batas:

- Satu task berisi satu endpoint, atau satu kelompok kecil yang berbagi tabel dan alur yang sama.
- Task yang menyentuh lebih dari satu service ditandai `lintas-service` dan tidak dibuat di sini (lihat `api-design/` bagian 4).
- Task untuk perubahan skema (migration) dibuat terpisah dari task endpoint yang memakainya, dan selalu didahulukan.

**Terbuka:** granularitas final, per endpoint atau per kelompok endpoint. Keputusan ini mengubah jumlah task secara signifikan.

## 3. Isi setiap task

Setiap task di `tasks.md` memuat:

| Field | Isi |
|---|---|
| ID | `T-{epic}-NN`, stabil, tidak dipakai ulang |
| Judul | Aksi konkret, mis. "Endpoint daftar DRK dengan filter periode" |
| Sumber | Referensi `E-n`, `AC-…`, `R-n`, dan operationId dari kontrak |
| Dependensi | ID task yang harus selesai dulu |
| Lingkup | Layer yang disentuh (migration, domain, repository, service, handler, DTO, test) |
| Kriteria selesai | Daftar cek yang bisa diverifikasi, diambil dari AC dan status code di kontrak |
| Estimasi | Dalam jam, dengan dasar satu kalimat |

Task tidak memuat kode. Detail implementasi (pola, file, test matrix) adalah wewenang spec.

## 4. Urutan

Urutan wajib:
1. Migration dan perubahan skema.
2. Repository dan domain.
3. Service dan logic bisnis.
4. Handler, route, DTO.
5. Test (unit, DTO, integrasi).

Task yang tidak punya dependensi boleh dikerjakan paralel. Task tanpa sumber (`E-n` atau `AC`) tidak boleh dibuat.

## 5. Sumber kebenaran

- Kontrak beku adalah sumber tunggal untuk endpoint, request, response, dan status code.
- Register dipakai untuk AC dan rule yang tidak ada di kontrak.
- ERD dipakai untuk nama tabel dan kolom. Task tidak mendesain ulang skema.
- Task tidak membuka PRD.

## 6. Gate

**G3 — review tasks.md:** user meninjau daftar task sebelum dianggap final. Tidak ada task yang masuk ke tracker sebelum G3 disetujui.

## 7. Integrasi ke JK Work

**Terbuka.** Usulan:
- `tasks.md` adalah sumber utama. Rincian task tinggal di sana, di dalam codebase.
- JK Work hanya menerima task besar, yaitu satu item per epic atau per fitur yang disetujui di G3, dengan link ke `tasks.md`.
- Sinkronisasi ke JK dilakukan setelah G3, tidak otomatis.

Keputusan yang perlu dikonfirmasi: apakah satu task JK per epic, per fitur, atau per kelompok endpoint.

## 8. Batas

- Tidak menulis kode, migration, atau spec.
- Tidak membuat atau mengubah task di JK Work tanpa persetujuan user.
- Tidak git commit/push.

## 9. Spec implementasi (posisi belum diputuskan)

Spec per EP (`implementation-spec`) memakai `tasks.md` sebagai masukan. Posisinya belum final: bisa menjadi bagian capability ini, atau capability sendiri. Dibahas setelah task breakdown disetujui.
