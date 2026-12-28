---
name: jk-work
description: Use when managing tasks or subtasks in JKwork (jk-work MCP) for Muhammad Arif Sulaksono — creating tasks/subtasks, updating status/priority/assignee/title, listing or checking open tasks, adding comments, time tracking (start/stop session), or recording AI token usage per timer.
---

# JK Work

Kelola task JKwork lewat MCP `jk-work`. Default ke workspace dan user Arif; jangan minta ulang kedua ID ini.

> Template di dalam kit `jk-usage/skills/jk-work/`. Saat harness meng-install kit, sesuaikan path helper (`<repo>`) dan, bila perlu, konstanta workspace/user.

## Konstanta

- Workspace ID: `3om1b8bgi`
- User ID Arif: `64` (MUHAMMAD ARIF SULAKSONO, arif.sulaksono@smartlink.id)
- Status valid (workspace default): `todo`, `on-progress`, `blocker`, `completed`
- Priority valid: `p0`, `p1`, `p2`, `p3`

Tool MCP di-load lazy. Panggil `ToolSearch` dengan `select:<nama tool>` dulu sebelum memakai tool yang belum pernah dipakai di sesi ini.

## Operasi

### Lihat task milik Arif yang belum completed

1. `search_tasks` dengan `workspace_id=3om1b8bgi`, `assignee_id=64`. Hasil maksimal 50 baris.
2. Buang yang `status` = `completed`.
3. Beberapa task tidak menampilkan `status` di hasil search. Untuk task seperti itu, panggil `get_tasks` (maks 12 ID per panggilan) sebelum menyimpulkan status.
4. Tampilkan ringkas: judul, status, priority, due date, ID. Tandai task yang parent-nya on-progress tapi semua subtask-nya sudah completed.

### Tambah task atau subtask

- `create_task` dengan `parent_id`:
  - ID list untuk task baru di list.
  - ID task untuk subtask.
- Assignee via `assignee_ids: [64]` bila user minta ditugaskan ke Arif.
- Status dan priority hanya boleh nilai di daftar atas. Jika tidak disebut, biarkan default.
- Judul ditulis persis seperti yang diberikan user. Jangan diringkas atau diterjemahkan.

### Ubah status, priority, judul, atau assignee

- `update_task` dengan `props`, contoh `{"status": "completed"}` atau `{"priority": "p1"}`.
- Setelah update, verifikasi dengan `get_task` dan laporkan nilai yang tersimpan.
- Jika user minta menutup task induk, cek dulu semua subtask-nya. Jika masih ada yang belum completed, tanyakan dulu.

### Komentar

- `create_task_comment` dengan `task_id`. Pakai `parent_comment_id` hanya kalau membalas komentar tertentu.
- Lihat komentar lama dengan `list_task_comments` sebelum menambah komentar yang berpotensi duplikat.

### Time tracking (session)

Semua session tercatat atas nama caller (panggilan MCP), jadi tidak perlu `assignee`.

- **Mulai:** `start_session(task_id, workspace_id)`. Maksimal 5 session running per akun, bukan per task. Balasannya berisi `jk_session_id`.
- **Selesai:** `stop_session(session_id, workspace_id, ai_usage?)`. Hanya session milik caller.
- **Koreksi setelah stop:** `edit_session(session_id, workspace_id, ai_usage?, started_at?, ended_at?, note?)`. Tidak boleh edit session orang lain, termasuk admin.
- **Manual (range waktu, tanpa timer):** `create_manual_session(task_id, workspace_id, started_at, ended_at, note?, ai_usage?)`. RFC3339.
- **Hapus:** `delete_session(session_id, workspace_id)`. Admin-only.
- **Konfirmasi:** start/stop session adalah operasi ringan, langsung jalankan atas permintaan eksplisit. Hapus session hanya atas permintaan eksplisit.

### Token usage AI per timer (protokol jk-usage v2)

Token usage dicatat per **timer JK**, bukan per task. Satu task boleh punya banyak timer (mis. service Access, lalu Accounting). Satu timer boleh punya banyak percakapan runner.

Baca `jk-usage/README.md` di kit dulu bila belum pernah. Helper: `python3 <repo>/jk-usage/jk-usage.py`. Ledger per task: `~/.jk-work/<app>/<epic>/sessions_<task>.json`.

Adapter counter per runner ada di `jk-usage/runners/`. Untuk Claude Code, baca `runners/claude-code.md`.

Alur mulai timer:
1. `start_session(task_id, workspace_id)` → catat `jk_session_id`.
2. `jk-usage.py open-timer --app <app> --epic <epic> --task <task> --workspace 3om1b8bgi --jk-session <sid> --service <svc> --device <device>`
3. Untuk tiap percakapan runner yang mengerjakan timer ini: `jk-usage.py bind-runner --task <task> --jk-session <sid> --runner <runner> --runner-session <rsid> --usage-json '<array>'`. Baseline dari counter sekarang, atau otomatis dari snapshot terakhir bila percakapan itu sudah pernah diukur.

Alur stop:
4. Untuk tiap runner session di timer ini: `jk-usage.py snapshot --task <task> --runner-session <rsid> --usage-json '<array>'`.
5. `jk-usage.py close-timer --task <task> --jk-session <sid>` mencetak payload `ai_usage`.
6. `stop_session(session_id, workspace_id, ai_usage=<payload>)`.
7. `jk-usage.py record-sent --task <task> --jk-session <sid> --action stop_session`.

Alur koreksi setelah stop:
8. `edit_session(session_id, workspace_id, ai_usage=<payload baru>)`, lalu `record-sent --action edit_session`.

Aturan:
- Counter yang dikirim harus **kumulatif** sejak percakapan dimulai. Jangan jumlahkan angka per request.
- Kirim `ai_usage` sebagai array utuh. Mengirim `[]` menghapus data; omit berarti tidak berubah.
- Jika ada percakapan tanpa snapshot atau counter tidak terbukti, timer ditandai `partial`. Sebutkan itu saat melapor.
- Jangan membuat dua timer terbuka di device yang sama untuk task yang sama. Satu runner session tidak boleh aktif di dua timer terbuka.
- Jangan campur dua cara telemetri di task yang sama. Runner dengan pola sesi utama + executor tidak didukung di kit ini.

## Aturan

- Perubahan yang menyentuh task orang lain (assignee lain, status task bersama) atau menutup banyak task sekaligus: konfirmasi dulu ke user.
- Membuat, mengubah status, atau mengubah judul task milik Arif atas permintaan eksplisit: langsung kerjakan, lalu laporkan hasilnya.
- Jangan hapus task (`delete_task`) kecuali user minta eksplisit dan sudah menyebut task yang dimaksud.
- Laporkan ID task yang dibuat atau diubah agar bisa dicek ulang.

## Contoh

Permintaan: "tambahkan subtask X di Bugfix gladi bersih"
→ `create_task(workspace_id=3om1b8bgi, parent_id=ecnrkon3w, title=X, assignee_ids=[64])`

Permintaan: "task apa saja yang belum selesai punyaku?"
→ `search_tasks(assignee_id=64)`, filter non-completed, `get_tasks` untuk yang tanpa status.

Permintaan: "tandai subtask v346wcd5b on-progress"
→ `update_task(task_id=v346wcd5b, props={"status": "on-progress"})`, lalu `get_task` untuk verifikasi.
