# Runner adapter: Codex

## Di mana counter token

Codex CLI menyimpan rollout per thread di `~/.codex/sessions/**/*.jsonl` (atau `CODEX_HOME/sessions/`). Counter token ada di event `token_count`.

Ada dua pola. Hanya **pola A** yang didukung di kit ini. **Pilih satu per task dan jangan campur.**

## Pola A: satu percakapan Codex per timer (protokol jk-usage)

Cocok bila satu thread Codex mengerjakan satu timer.

1. `open-timer` dengan `jk_session_id` dari `start_session`.
2. Ambil counter **kumulatif** thread itu per model dari `jk_usage.py` (mode `collect --from-start` untuk transcript yang khusus untuk timer ini, atau baca `token_count` terakhir).
3. Susun `--usage-json`:

   | field jk-usage | dari jk_usage.py |
   |---|---|
   | `model` | model dari `turn_context` |
   | `input` | `input_tokens` + `cached_input_tokens` (tulis definisinya di ringkasan) |
   | `output` | `output_tokens` + `reasoning_output_tokens` |
   | `cache_read` | `cached_input_tokens` |
   | `cache_write` | `cache_write_input_tokens` |

4. `bind-runner --runner codex --runner-session <thread-id>` saat mulai, `snapshot` saat stop, lalu `close-timer`.

## Pola B: sesi utama + executor (tidak didukung di kit ini)

Cocok bila ada parent thread dan executor thread untuk satu timer. Pola ini tidak diimplementasikan di `jk-usage.py`. Jika dibutuhkan, buat adapter terpisah dan jangan memasukkannya ke format ledger yang sama.

## Catatan

- Kalau thread Codex dipakai untuk dua timer, perlakukan seperti Claude Code: `bind-runner` ulang dengan thread-id yang sama; baseline otomatis dari snapshot terakhir.
- `jk_usage.py` menghitung selisih, bukan total. Untuk `--usage-json` jk-usage perlu **total kumulatif**, jadi gunakan `--from-start` atau baca counter absolut.
