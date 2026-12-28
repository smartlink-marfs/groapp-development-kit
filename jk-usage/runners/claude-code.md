# Runner adapter: Claude Code

## Di mana counter token

Dua sumber, keduanya kumulatif sejak percakapan (`session_id`) dimulai:

1. **`~/.claude/metrics/costs.jsonl`** (utama). Ditulis hook cost-tracker plugin `ecc` pada setiap event Stop. Satu baris per event; **baris terakhir per `session_id` adalah counter terbaru**.
   Field: `session_id`, `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_write_tokens`, `model`, `timestamp`.
2. **Transcript** `~/.claude/projects/<project-slug>/<session_id>.jsonl` (cadangan). Tiap message assistant punya `usage` per request; jumlahkan semua untuk mendapat total percakapan.

`input_tokens` di kedua sumber sudah mencakup seluruh context per request, jadi bukan increment. Jangan dijumlahkan antar baris.

## Mapping ke `--usage-json`

| field jk-usage | dari costs.jsonl |
|---|---|
| `model` | `model` |
| `input` | `input_tokens` |
| `output` | `output_tokens` |
| `cache_read` | `cache_read_tokens` |
| `cache_write` | `cache_write_tokens` |

## Cara membaca counter

```bash
SID=<claude session_id>
ROW=$(grep "\"session_id\":\"$SID\"" ~/.claude/metrics/costs.jsonl | tail -1)
echo "$ROW"
```

Lalu bentuk array untuk `--usage-json`:

```bash
USAGE=$(python3 -c "import json,sys; r=json.loads(sys.argv[1]); print(json.dumps([{'model': r['model'], 'input': r['input_tokens'], 'output': r['output_tokens'], 'cache_read': r['cache_read_tokens'], 'cache_write': r['cache_write_tokens']}]))" "$ROW")
```

Gunakan `$USAGE` untuk `bind-runner` (saat percakapan baru diikat ke timer) dan `snapshot` (saat timer ditutup).

## Aturan khusus Claude Code

- Satu `session_id` Claude Code = satu `runner_session_id`. Bila sesi Claude diganti (context panjang), `session_id` baru → `bind-runner` baru ke timer yang sama.
- Bila percakapan yang sama dilanjutkan di timer lain (`--resume` atau dilanjutkan setelah stop), cukup `bind-runner` dengan `session_id` yang sama; `jk-usage.py` mengambil baseline dari snapshot terakhir secara otomatis.
- Jika `costs.jsonl` tidak punya baris untuk `session_id` (hook tidak aktif), pakai transcript dan tandai timer `partial` bila ada percakapan tanpa angka.
