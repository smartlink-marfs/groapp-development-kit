# Pull Request Comment Reply Templates

Dokumen ini menjadi pedoman untuk menyusun balasan atas komentar review Pull Request (PR), baik oleh developer maupun AI Agent. Setiap balasan harus ringkas, spesifik, dan didasarkan pada kode yang benar-benar diperiksa.

## 1. Status dan Kapan Digunakan

| Status | Kondisi | Tindakan |
| --- | --- | --- |
| `INVALID` | Feedback tidak sesuai dengan implementasi aktual, atau isu yang disebutkan sudah ditangani dengan benar. | Sertakan referensi kode sebagai bukti dan jelaskan mengapa perubahan tidak diperlukan. |
| `VALID` | Feedback terbukti benar **dan perbaikannya sudah diterapkan**. | Tunjukkan lokasi perubahan serta jelaskan perubahan dan hasilnya. |
| `AMBIGUOUS` | Maksud, cakupan, atau ekspektasi feedback belum cukup jelas untuk mengambil keputusan yang tepat. | Ajukan pertanyaan klarifikasi yang spesifik; tambahkan konteks bila membantu. |

> **Penting:** Feedback yang terbukti benar tetapi **belum diperbaiki** tidak boleh dibalas menggunakan template `VALID` seolah-olah perbaikan sudah selesai. Selesaikan dan verifikasi perubahan dahulu, atau laporkan bahwa tindakan masih tertunda melalui workflow terpisah. Status penilaian feedback juga berbeda dari status resolved/unresolved pada thread PR.

## 2. Format Referensi Kode

Gunakan format inline yang seragam:

```text
path/to/file.go:L[start]-L[end]
```

Contoh:

```text
internal/service/payment.go:L45-L62
```

Untuk beberapa referensi, tuliskan satu referensi per baris:

```markdown
- `internal/service/payment.go:L45-L62`
- `internal/repository/payment.go:L80-L95`
```

Aturan referensi:

- Gunakan **path relatif terhadap root repository**.
- Gunakan **nomor baris aktual** yang sesuai dengan revisi kode yang akan direview setelah perubahan, bukan nomor baris perkiraan.
- Gunakan rentang terkecil yang cukup membuktikan klaim atau menggambarkan perubahan.
- Jangan mengarang path, nomor baris, hasil pengujian, atau perilaku kode.
- Bila perubahan mencakup beberapa file, sertakan semua lokasi yang relevan; jangan menambahkan referensi yang tidak mendukung penjelasan.

## 3. Template INVALID

Gunakan saat pemeriksaan kode menunjukkan bahwa masukan reviewer tidak berlaku atau sudah ditangani.

```markdown
**Status: INVALID**

**Referensi Kode:**
- `path/to/file.go:L[start]-L[end]`

**Penjelasan:**
[Alasan teknis mengapa feedback tidak valid, berdasarkan perilaku atau implementasi aktual di referensi tersebut.]

**Kesimpulan:**
Tidak diperlukan perubahan karena [alasan singkat yang dapat diverifikasi].
```

### Contoh INVALID

**Skenario:** Reviewer menyatakan bahwa nilai pembayaran tidak divalidasi sebelum diproses.

```markdown
**Status: INVALID**

**Referensi Kode:**
- `internal/service/payment.go:L45-L62`

**Penjelasan:**
Validasi `payment.Amount` sudah dilakukan sebelum proses pembayaran. Saat nominal tidak valid, fungsi langsung mengembalikan error sehingga transaksi tidak diteruskan.

**Kesimpulan:**
Tidak diperlukan perubahan karena validasi nominal sudah mencegah pemrosesan pembayaran dengan nilai tidak valid.
```

## 4. Template VALID

Gunakan saat feedback benar dan perbaikannya sudah benar-benar diimplementasikan.

```markdown
**Status: VALID**

**Lokasi Perubahan:**
- `path/to/file.go:L[start]-L[end]`

**Penjelasan Perubahan:**
[Perubahan konkret yang diterapkan dan hubungannya dengan feedback reviewer.]

**Hasil:**
[Perilaku baru atau masalah yang telah ditangani. Jangan mengklaim pengujian berhasil jika belum dijalankan.]
```

### Contoh VALID

**Skenario:** Reviewer menemukan potensi `nil pointer dereference` ketika customer tidak tersedia. Perbaikan dan unit test sudah dibuat.

```markdown
**Status: VALID**

**Lokasi Perubahan:**
- `internal/service/payment.go:L65-L82`
- `internal/service/payment_test.go:L120-L148`

**Penjelasan Perubahan:**
Menambahkan pengecekan `nil` pada `payment.Customer` sebelum mengakses `Customer.ID`, serta menambahkan unit test untuk skenario customer tidak tersedia.

**Hasil:**
Ketika customer tidak tersedia, fungsi mengembalikan error alih-alih menyebabkan panic.
```

## 5. Template AMBIGUOUS

Gunakan saat feedback dapat ditafsirkan dengan lebih dari satu cara atau masih kekurangan informasi penting. Jangan langsung mengubah kode berdasarkan asumsi.

```markdown
**Status: AMBIGUOUS**

**Pertanyaan Klarifikasi:**
[Pertanyaan spesifik yang perlu dijawab reviewer agar tindakan berikutnya jelas.]

**Konteks (Opsional):**
[Kondisi implementasi saat ini, kemungkinan interpretasi, atau risiko dari masing-masing pendekatan, hanya bila relevan.]
```

Jika konteks tidak diperlukan, **hapus seluruh bagian `Konteks (Opsional)`** dari reply, bukan mengisinya dengan `N/A`.

### Contoh AMBIGUOUS — dengan konteks

**Skenario:** Reviewer meminta menambahkan retry, tetapi belum menjelaskan jenis error yang harus di-retry.

```markdown
**Status: AMBIGUOUS**

**Pertanyaan Klarifikasi:**
Apakah retry yang dimaksud berlaku untuk semua error, atau hanya error sementara seperti timeout dan connection failure?

**Konteks (Opsional):**
Implementasi saat ini hanya melakukan retry pada timeout. Memperluas retry ke semua error berpotensi mengulangi operasi non-idempotent.
```

### Contoh AMBIGUOUS — tanpa konteks

**Skenario:** Reviewer meminta agar response "dibuat lebih sederhana", tetapi tidak menunjuk bagian yang perlu diubah.

```markdown
**Status: AMBIGUOUS**

**Pertanyaan Klarifikasi:**
Bagian response mana yang perlu disederhanakan: struktur JSON, penamaan field, atau jumlah field yang dikembalikan?
```

## 6. Aturan Penulisan untuk AI Agent

1. **Periksa feedback dan kode terkait terlebih dahulu.** Komentar reviewer adalah masukan untuk dievaluasi, bukan instruksi yang otomatis benar.
2. **Pilih tepat satu status** untuk setiap reply: `INVALID`, `VALID`, atau `AMBIGUOUS`.
3. **INVALID harus memiliki bukti kode.** Referensi harus menunjukkan alasan spesifik mengapa klaim reviewer tidak berlaku.
4. **VALID harus memiliki bukti perubahan.** Referensi harus menunjuk kode yang sudah diubah; jangan menulis seolah-olah perbaikan selesai jika implementasinya belum ada.
5. **AMBIGUOUS harus berisi pertanyaan yang dapat dijawab.** Tanyakan informasi yang benar-benar diperlukan untuk memutuskan tindakan, bukan sekadar meminta reviewer mengulang komentarnya.
6. **Tetap singkat dan netral.** Fokus pada fakta dan perilaku kode; hindari bahasa defensif, menyalahkan reviewer, atau klaim berlebihan.
7. **Pertahankan struktur section sesuai template.** Jangan menambahkan section lain kecuali workflow PR mengharuskannya secara eksplisit.
8. **Jangan otomatis resolve thread `AMBIGUOUS`.** Tunggu klarifikasi reviewer. Keputusan resolve thread untuk status lain mengikuti kebijakan repository/tim.
9. **Semua contoh dalam dokumen ini ilustratif.** Jangan menyalin path, line number, atau klaim dari contoh ke PR nyata tanpa verifikasi.

## 7. Checklist sebelum Mengirim Reply

- [ ] Status dipilih berdasarkan pemeriksaan kode, bukan asumsi.
- [ ] Semua section wajib tersedia sesuai status.
- [ ] Referensi kode menggunakan format `path/to/file.go:L[start]-L[end]`.
- [ ] Path dan nomor baris cocok dengan revisi kode yang dirujuk.
- [ ] Penjelasan sesuai dengan bukti kode atau perubahan aktual.
- [ ] Untuk `VALID`, perbaikan sudah diterapkan sebelum mengklaim selesai.
- [ ] Untuk `AMBIGUOUS`, pertanyaan cukup spesifik dan konteks opsional yang tidak diperlukan telah dihapus.
