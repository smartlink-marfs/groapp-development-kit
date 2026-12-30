# Runner adapter: Claude Code

Claude Code memuat protokol lewat command dan agent. Aturan tetap di `bitbucket-review/PROTOCOL.md`.

## Komponen yang dipakai

| Komponen | Lokasi | Peran |
|---|---|---|
| Command `/pr-review` | `~/.claude/commands/pr-review.md` | Entry point. Meneruskan URL dan filter ke orchestrator. |
| Orchestrator `sc-orchv2` | `~/.claude/agents/sc-orch-v2.md`, mode `PR_REVIEW_FEEDBACK` | Mengatur checkpoint, fix, verifikasi, dan persetujuan. |
| Reviewer `bb-pr-reviewer` | `bitbucket-review/agents/bitbucket-pr-reviewer.md` (kit ini) | Retrieval, assessment, laporan, dan reply/resolve yang disetujui. Pasang ke `~/.claude/agents/` (lihat bagian Pemasangan). |
| Template reply | `bitbucket-review/templates/reply-templates.md` (kit ini) | Format reply per verdict. |

Agent dan command di atas adalah salinan Claude-spesifik. Bila aturan di `bitbucket-review/PROTOCOL.md` berubah, perbarui agent/command agar tetap sesuai.

## Pemasangan

Agent `bb-pr-reviewer` harus ada di salah satu lokasi berikut agar Claude Code bisa memanggilnya:

```bash
mkdir -p ~/.claude/agents
cp bitbucket-review/agents/bitbucket-pr-reviewer.md ~/.claude/agents/
```

Atau salin ke `.claude/agents/` di root repo jika ingin dipakai hanya untuk proyek itu.

Catatan: frontmatter agent memakai `model: coding`. Nilai ini spesifik untuk setup tertentu; jika di mesin Anda tidak dikenali, ganti dengan model yang tersedia.

## Cara menjalankan

```
/pr-review https://bitbucket.org/<workspace>/<repo>/pull-requests/<id> [filter tambahan]
```

Alur yang diharapkan:

1. Command memanggil agent `sc-orchv2` dengan URL dan filter.
2. Orchestrator menjalankan mode `PR_REVIEW_FEEDBACK`, lalu mendelegasikan retrieval dan penulisan laporan ke `bb-pr-reviewer`.
3. Fix `VALID` Low effort dikerjakan dan diverifikasi.
4. Reply dan resolve hanya setelah persetujuan eksplisit atas preview.

## Catatan kepatuhan

- Command dan agent tidak boleh menjadi sumber aturan baru. Jika ada aturan yang hanya tertulis di sana, pindahkan ke `bitbucket-review/PROTOCOL.md`.
- Agent `bb-pr-reviewer` menulis cache ke `.claude/knowledge/bb-pr-reviewer-cache.md`. Itu opsional sesuai bagian 9 protokol.
