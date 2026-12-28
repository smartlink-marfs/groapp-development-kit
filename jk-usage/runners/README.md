# Runner adapters

Setiap adapter menjelaskan **di mana counter token runner itu** dan cara memetakannya ke `--usage-json` (`input`, `output`, `cache_read`, `cache_write`, per model). Protokol dan format ledger tidak bergantung pada adapter.

| Runner | File | Status |
|---|---|---|
| Claude Code | [claude-code.md](claude-code.md) | siap — `~/.claude/metrics/costs.jsonl`, baris terakhir per `session_id` |
| Codex | [codex.md](codex.md) | siap — pola A (satu thread per timer); pola B (sesi utama + executor) tidak didukung |
| Pi | [pi.md](pi.md) | placeholder — counter belum diverifikasi |
| Generic / manual | [generic.md](generic.md) | siap — counter kumulatif dari operator, timer ditandai `partial` bila tidak terbukti |

Menambah runner: salin `generic.md`, isi sumber counter kumulatif dan pemetaannya, lalu daftarkan di tabel ini.
