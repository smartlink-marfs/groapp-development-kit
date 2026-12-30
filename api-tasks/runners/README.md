# Runner adapters — api-tasks

Adapter menjelaskan cara harness memuat dan menjalankan [api-tasks/PROTOCOL.md](../PROTOCOL.md). Jika ada konflik, `PROTOCOL.md` yang menang.

| Harness | File | Status |
|---|---|---|
| Claude Code | [claude-code.md](claude-code.md) | siap (belum diuji end-to-end) |
| Codex, Pi, generic | [generic.md](generic.md) | siap |

Capability ini tidak punya agent. Seluruh pekerjaannya ada di skill `task-breakdown`, sehingga cukup satu sesi.
