# Runner adapter: Codex

Codex tidak memakai command atau agent Claude. Jalankan protokol dalam satu sesi dengan langkah berikut.

## Persiapan

1. Pastikan `BITBUCKET_EMAIL` dan `BITBUCKET_API_TOKEN` sudah di-set di shell. Jangan minta nilainya lewat chat.
2. Sediakan instruksi sistem atau `AGENTS.md` di root repo yang merujuk ke `bitbucket-review/PROTOCOL.md`. Contoh:
   ```
   Untuk review komentar Bitbucket PR, ikuti bitbucket-review/PROTOCOL.md.
   Gunakan bitbucket-review/templates/report-template.md dan reply-templates.md.
   ```
3. Mulai sesi di root repo PR.

## Cara menjalankan

Berikan prompt:

```
Review komentar Bitbucket PR ini sesuai bitbucket-review/PROTOCOL.md: <URL PR> [filter tambahan]
```

## Pemetaan langkah ke Codex

| Protokol | Di Codex |
|---|---|
| Retrieval HTTP | Jalankan `curl` dengan Basic auth dari env (`-u "$BITBUCKET_EMAIL:$BITBUCKET_API_TOKEN"`), tanpa `set -x`. |
| Checkout lokal | Git baca saja (`git log`, `git diff`, `git show`). |
| Laporan | Tulis ke `reports/bitbucket-pr-review/`, update file yang sama pada tahap lanjutan. |
| Persetujuan | Tampilkan preview, tunggu jawaban eksplisit di sesi, baru kirim POST reply/resolve. |
| Sub-agent | Jika Codex tidak punya sub-agent, kerjakan retrieval, assessment, dan fix secara berurutan dalam satu sesi. Aturan lain tetap berlaku. |

## Catatan

- Status adapter ini belum diuji end-to-end. Verifikasi dulu dengan satu PR uji sebelum dipakai untuk PR nyata.
- Jika sandbox Codex memblokir HTTPS ke `api.bitbucket.org`, minta izin jaringan untuk run itu. Jangan mencari kredensial lain.
