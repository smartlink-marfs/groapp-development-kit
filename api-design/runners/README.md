# Runner adapters — api-design

Adapter menjelaskan cara harness memuat dan menjalankan [api-design/PROTOCOL.md](../PROTOCOL.md). Adapter tidak mengubah aturan. Jika ada konflik, `PROTOCOL.md` yang menang.

| Harness | File | Status |
|---|---|---|
| Claude Code | [claude-code.md](claude-code.md) | siap (belum diuji end-to-end) |
| Codex | [codex.md](codex.md) | siap (belum diuji end-to-end) |
| Pi | [pi.md](pi.md) | placeholder, mekanisme skill belum diverifikasi |
| Generic / manual | [generic.md](generic.md) | siap |

Menambah harness: salin `generic.md` ke `<nama>.md`, isi cara memuat skill dan memanggil shell, lalu daftarkan di tabel ini.
