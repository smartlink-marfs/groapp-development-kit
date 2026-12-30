# Setup Bitbucket PR Review

Panduan pemasangan untuk rekan yang ingin memakai kit `bitbucket-review` dari harness apa pun. Urutannya: prasyarat, pemasangan sesuai harness, lalu smoke test.

Aturan lengkap ada di [bitbucket-review/PROTOCOL.md](bitbucket-review/PROTOCOL.md). Dokumen ini hanya menjelaskan cara menyiapkan harness supaya membaca dan mengikuti protokol itu.

## 1. Prasyarat

| Kebutuhan | Keterangan |
|---|---|
| Environment variable | `BITBUCKET_EMAIL` (email Atlassian) dan `BITBUCKET_API_TOKEN` (API token dengan scope pull request). Set di shell, jangan tempel di chat. |
| Akses jaringan | HTTPS ke `api.bitbucket.org`. |
| Git | Repo PR sudah di-clone. Kit hanya memakai perintah Git baca; tidak ada fetch, pull, atau checkout. |
| Nama model agent | Agent `bb-pr-reviewer` memakai `model: coding`. Jika harness Anda tidak mengenal nama ini, ganti di frontmatter agent dengan model yang tersedia. |

Contoh set env (di `~/.bashrc`, `~/.zshrc`, atau profil shell lain):

```bash
export BITBUCKET_EMAIL="nama@perusahaan.com"
export BITBUCKET_API_TOKEN="..."
```

Buka shell baru atau jalankan `source` pada profil. Cek apakah variabel terbaca tanpa mencetak nilainya:

```bash
[ -n "${BITBUCKET_EMAIL:-}" ] && [ -n "${BITBUCKET_API_TOKEN:-}" ] && echo "credential: ok" || echo "credential: missing"
```

Jika hasilnya `missing`, perbaiki dulu sebelum lanjut.

## 2. Pemasangan per harness

Pilih salah satu sesuai harness Anda. Setiap harness harus membaca `bitbucket-review/PROTOCOL.md` sebelum menerima URL PR.

### A. Claude Code

Pasang agent reviewer ke lokasi agent Claude:

```bash
mkdir -p ~/.claude/agents
cp bitbucket-review/agents/bitbucket-pr-reviewer.md ~/.claude/agents/
```

Command `/pr-review` dan agent `sc-orchv2` adalah setup Claude yang sudah ada di mesin pemilik kit. Jika rekan belum punya keduanya, jalankan review dengan prompt langsung ke sesi Claude Code:

```
Baca bitbucket-review/PROTOCOL.md dan ikuti aturannya. Gunakan agent bb-pr-reviewer untuk retrieval dan penulisan laporan.
Review komentar PR ini: <URL PR>
```

Jika agent `bb-pr-reviewer` belum terpasang, Claude Code tetap bisa menjalankan protokol langsung dari `bitbucket-review/PROTOCOL.md`, tanpa subagent.

### B. Codex

Tambahkan blok berikut ke `AGENTS.md` di root repo PR (buat file-nya jika belum ada):

```markdown
## Bitbucket PR review

Untuk review komentar Bitbucket PR, ikuti `bitbucket-review/PROTOCOL.md`.
Gunakan `bitbucket-review/templates/report-template.md` untuk laporan dan `bitbucket-review/templates/reply-templates.md` untuk reply.
Jangan menulis ke Bitbucket tanpa persetujuan eksplisit untuk preview yang ditampilkan di sesi.
```

Mulai sesi Codex di root repo, lalu berikan prompt:

```
Review komentar Bitbucket PR ini: <URL PR>
```

Codex akan membaca `AGENTS.md`, lalu mengikuti `bitbucket-review/PROTOCOL.md`. Pemetaan langkah ada di [runners/codex.md](runners/codex.md).

### C. Harness lain (generic)

Untuk harness yang bisa membaca file dan menjalankan shell, mulai dari [runners/generic.md](runners/generic.md). Berikan instruksi awal:

```
Baca bitbucket-review/PROTOCOL.md sebelum melakukan apa pun.
Patuhi aturan kredensial, read-only Git, dan persetujuan reply/resolve.
Laporan ditulis ke reports/bitbucket-pr-review/.
```

### D. Pi

Belum tersedia. Lihat [runners/pi.md](runners/pi.md).

## 3. Smoke test

Gunakan PR uji yang aman, misalnya PR dengan satu komentar yang belum resolved. Jangan pakai PR produksi untuk tes pertama.

Langkah:

1. **Cek kredensial.** Jalankan perintah cek di bagian 1. Hasilnya harus `credential: ok`.
2. **Jalankan review.** Berikan URL PR uji ke harness. Harness harus:
   - memvalidasi URL dan menolak host selain `bitbucket.org`;
   - mengambil metadata, komentar, dan diff satu kali;
   - membuat laporan di `reports/bitbucket-pr-review/<repo>-pr-<id>-<tanggal>.md`.
3. **Periksa laporan.** Pastikan:
   - teks komentar tersalin persis;
   - setiap temuan punya verdict, severity/effort (untuk `VALID`), dan status reply/resolve;
   - tidak ada draft reply, hasil unit test, atau commit hash di dalam laporan.
4. **Pastikan tidak ada write.** Jawab "tidak" saat harness menanyakan izin reply atau resolve. Setelah itu, cek di Bitbucket bahwa tidak ada komentar baru dan thread tidak berubah.
5. **Uji persetujuan (opsional).** Setujui satu reply dan periksa bahwa harness menampilkan preview lebih dulu: URL PR, comment ID, teks reply, dan thread yang akan di-resolve.

Setup dianggap berhasil jika langkah 1 sampai 4 lolos tanpa error.

## 4. Pemecahan masalah

| Gejala | Kemungkinan penyebab |
|---|---|
| `credential: missing` | Variabel belum di-export atau shell belum dimuat ulang. |
| HTTP 401 atau 403 | Token salah, kedaluwarsa, atau scope kurang. Periksa konfigurasi lokal; jangan membagikan token di chat. |
| Harness meminta URL padahal sudah diberikan | URL tidak valid, misalnya host bukan `bitbucket.org` atau path tidak berbentuk `/workspace/repo/pull-requests/id`. |
| Agent `bb-pr-reviewer` tidak ditemukan | File belum disalin ke `~/.claude/agents/` atau nama model di frontmatter tidak dikenali. |
| Laporan tidak terbentuk | Retrieval gagal sebelum data berguna. Cek pesan kegagalan di respons, bukan laporan kosong. |
