# Runner: Claude Code — api-design

## Memuat skill

Salin atau tautkan folder `api-design/skills/<nama>/` ke `.claude/skills/` di repo service, atau ke `~/.claude/skills/` untuk pemakaian lintas repo. Nama skill yang dipakai: `register-format`, `erd-physical-design`, `ddl-generation`, `openapi-authoring`, `api-contract-review`.

Skill merujuk file di luar foldernya (`../../PROTOCOL.md`, `../../references/`). Salin atau tautkan seluruh `api-design/` agar rujukan itu tetap berfungsi. Jangan menyalin skill satu per satu tanpa `references/`.

Skill dijalankan di sesi utama. Gate G1 dan G2 adalah dialog langsung dengan user.

## Memuat agent (percepatan, opsional)

Salin `api-design/agents/*.md` ke `.claude/agents/`. Agent punya frontmatter `name`, `description`, dan `tools`, sehingga Claude Code bisa mengenalinya. Agent yang tersedia: `design-intake`, `openapi-writer`, `devil-advocate`. Agent dipanggil untuk pekerjaan yang butuh konteks terisolasi atau paralel. Penulisan ERD dan DDL tidak memakai agent.

## Urutan yang disarankan

1. Sesi utama memuat skill dan membaca `PROTOCOL.md`.
2. Panggil `design-intake` (agent) untuk membuat register dari PRD.
3. Tampilkan Q di sesi utama untuk G1.
4. Jalankan `erd-physical-design` di sesi utama, lalu `openapi-authoring` per kelompok (agent `openapi-writer` bila paralel).
5. Jalankan mekanis, lalu `devil-advocate` (agent) untuk penilaian.
6. Tampilkan paket G2 di sesi utama.
7. Setelah G2: `ddl-generation`, lalu `task-breakdown` untuk fase api-tasks.

## Catatan

- Belum diuji end-to-end. Verifikasi sebelum dipakai di tim.
- Subagent tidak bisa bertanya ke user. Semua pertanyaan dikumpulkan di sesi utama.
