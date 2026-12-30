# Runner adapters

Adapter menjelaskan **cara harness memuat dan menjalankan** [bitbucket-review/PROTOCOL.md](../PROTOCOL.md). Adapter tidak mengubah aturan. Jika ada konflik, `bitbucket-review/PROTOCOL.md` yang menang.

| Harness | File | Status |
|---|---|---|
| Claude Code | [claude-code.md](claude-code.md) | siap — command `/pr-review` + agent `bb-pr-reviewer` |
| Codex | [codex.md](codex.md) | siap — instruksi satu sesi (belum diuji end-to-end) |
| Pi | [pi.md](pi.md) | placeholder — mekanisme skill/prompt belum diverifikasi |
| Generic / manual | [generic.md](generic.md) | siap — langkah manual yang bisa diikuti harness apa pun |

Menambah harness: salin `generic.md` ke `<nama>.md`, isi cara memuat protokol dan memanggil shell/HTTP, lalu daftarkan di tabel ini.
