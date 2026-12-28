# jk-usage

Protokol netral-runner untuk mencatat token usage AI ke timer JK Work, dengan rincian per percakapan runner.

## Masalah

Timer JK (`start_session` / `stop_session`) hanya mencatat durasi. Satu task bisa dikerjakan lewat beberapa timer (mis. service Access lalu Accounting), dan satu timer bisa mencakup beberapa percakapan runner (context panjang memaksa sesi baru di tengah pekerjaan). Counter token runner bersifat kumulatif sejak percakapan dimulai, sehingga angka saat stop tidak boleh langsung dikirim.

## Model data

```
task (1)
 └── jk_sessions[]            timer JK; banyak per task (service/lingkup berbeda)
      ├── runner_sessions[]   percakapan runner; banyak per timer
      │    ├── baseline        counter saat percakapan diikat ke timer
      │    ├── snapshot_end    counter terakhir yang dibaca
      │    └── delta           snapshot_end − baseline (per model)
      └── ai_usage            jumlah delta semua runner_sessions timer ini (dikirim ke JK)
```

Aturan:

1. **Sumber kebenaran adalah `delta`.** `ai_usage` timer dihitung ulang dari `delta` setiap kali timer ditutup; tidak pernah ditambahkan manual.
2. **Satu runner session hanya boleh aktif di satu timer terbuka.** Kalau percakapan berlanjut ke timer lain setelah timer sebelumnya ditutup, baseline-nya adalah snapshot terakhir (`continues_from` mencatat asalnya), supaya token yang sudah tercatat tidak dihitung dua kali.
3. **Satu device hanya boleh punya satu timer terbuka per task.** Timer di device berbeda boleh paralel.
4. **Kirim ke JK sekali per timer (`stop_session`), lalu `edit_session` bila ada koreksi.** `ai_usage` JK menggantikan seluruh array, jadi selalu kirim array lengkap.
5. **`partial`** ditandai bila ada runner session tanpa snapshot.

## Lokasi file

```
~/.jk-work/<app>/<epic>/sessions_<task>.json
```

- Home bisa diubah dengan `JK_USAGE_HOME`.
- Satu file per task. Tidak ada file global.
- Lokal per device, tidak di-commit. Device lain menulis file-nya sendiri; total gabungan dihitung saat menutup timer di device mana pun.

## Format file

```json
{
  "schema": "groapp.jk-usage.v2",
  "app": "groapp",
  "epic": "adjustment",
  "task_id": "joxnudqmp",
  "workspace_id": "3om1b8bgi",
  "list_id": "ob9ikt9wz",
  "jk_sessions": [
    {
      "jk_session_id": "<dari start_session>",
      "service": "access",
      "device": "be",
      "status": "closed",
      "started_at": "2026-12-18T07:28:16Z",
      "ended_at": "2026-12-18T09:52:09Z",
      "runner_sessions": [
        {
          "runner": "claude-code",
          "runner_session_id": "<id dari harness>",
          "bound_at": "2026-12-18T07:28:16Z",
          "baseline":     [{"model": "agnes-3.0-flash", "input": 562032, "output": 2097, "cache_read": 0, "cache_write": 0}],
          "snapshot_end": [{"model": "agnes-3.0-flash", "input": 2620999, "output": 9283, "cache_read": 0, "cache_write": 0}],
          "snapshot_at": "2026-12-18T09:52:09Z",
          "delta":        [{"model": "agnes-3.0-flash", "input": 2058967, "output": 7186, "cache_read": 0, "cache_write": 0}],
          "continues_from": null
        }
      ],
      "partial": false,
      "ai_usage": [
        {"model": "agnes-3.0-flash", "input_tokens": 2058967, "output_tokens": 7186, "cache_read_tokens": 0, "cache_write_tokens": 0}
      ],
      "sent_to_jk": [
        {"at": "2026-12-18T09:52:10Z", "action": "stop_session", "reported_via": "mcp", "ai_usage": [], "partial": false}
      ]
    }
  ]
}
```

Catatan: contoh di atas memakai angka uji nyata. Sesi-B yang tidak nyata tidak dimasukkan.

## Perintah

```
jk-usage.py open-timer   --app A --epic E --task T --workspace W --jk-session S --service X --device D [--list-id L]
jk-usage.py bind-runner  --task T --jk-session S --runner R --runner-session RS --usage-json J
jk-usage.py snapshot     --task T --runner-session RS --usage-json J
jk-usage.py close-timer  --task T --jk-session S      # cetak payload untuk stop_session / edit_session
jk-usage.py record-sent  --task T --jk-session S --action stop_session|edit_session
jk-usage.py show | total | list
```

`--usage-json` adalah array per model, berisi counter **kumulatif** yang dibaca dari runner:

```json
[{"model": "agnes-3.0-flash", "input": 2620999, "output": 9283, "cache_read": 0, "cache_write": 0}]
```

`--app` dan `--epic` boleh dihilangkan untuk `show` / `total` / `snapshot` / `close-timer` / `record-sent` bila task-nya hanya ada di satu ledger.

## Alur

**Mulai timer**
1. `start_session(task_id)` → dapat `jk_session_id`.
2. `open-timer` dengan `jk_session_id` itu.
3. Untuk tiap percakapan runner yang mengerjakan timer ini: baca counter sekarang → `bind-runner`.
   - Percakapan baru: baseline dari counter sekarang (biasanya nol).
   - Percakapan lanjutan: baseline dari snapshot terakhir, otomatis.

**Selama kerja**
4. Bila percakapan runner diganti (context panjang, resume), ulangi langkah 3 dengan `runner_session` baru. Timer tetap sama.

**Stop**
5. Untuk tiap runner session di timer ini: baca counter terakhir → `snapshot`.
6. `close-timer` → payload `ai_usage`.
7. `stop_session(session_id, workspace_id, ai_usage)` dari payload.
8. `record-sent --action stop_session`.

**Koreksi setelah stop**
9. `edit_session(session_id, workspace_id, ai_usage)` dengan payload baru.
10. `record-sent --action edit_session`.

## Kontrak `ai_usage` (MCP JK)

| field | wajib | catatan |
|---|---|---|
| `model` | ya | string ≤100 karakter |
| `input_tokens` | ya | integer ≥0 |
| `output_tokens` | ya | integer ≥0 |
| `cache_read_tokens` | tidak | integer ≥0 |
| `cache_write_tokens` | tidak | integer ≥0 |

Maksimal 10 item. Array dikirim utuh; `[]` menghapus data, omit tidak mengubah.

## Menambah runner baru

1. Salin `runners/generic.md` ke `runners/<nama>.md`.
2. Isi di mana counter kumulatif runner dibaca dan bagaimana memetakannya ke `input`/`output`/`cache_read`/`cache_write`.
3. Daftar di `runners/README.md`.

Runner tidak mengubah protokol atau format file; cukup menyediakan counter.

## Batasan

- Kit ini untuk runner yang mengikat percakapan ke timer secara eksplisit (Claude Code, Pi, OpenCode, atau Codex satu percakapan per timer).
- Runner dengan pola sesi utama + executor (beberapa thread untuk satu timer) tidak didukung di sini. Jika dibutuhkan, tambahkan adapter baru di `runners/`, bukan mengubah format ledger.
- Jangan campur dua cara di satu task.
