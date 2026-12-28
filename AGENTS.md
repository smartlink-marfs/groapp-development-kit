# Token usage JK Work

Untuk runner tanpa pola sesi utama + executor (mis. Claude Code, Pi, atau Codex satu percakapan per timer), gunakan protokol netral [jk-usage](jk-usage/README.md): ledger lokal per task di `~/.jk-work/<app>/<epic>/sessions_<task>.json` lewat `jk-usage/jk-usage.py`. Satu task boleh punya banyak timer JK, dan satu timer boleh punya banyak percakapan runner; `ai_usage` dikirim per timer berdasarkan delta counter kumulatif. Adapter per runner ada di `jk-usage/runners/`. Jangan campur dua cara telemetri di satu task.
