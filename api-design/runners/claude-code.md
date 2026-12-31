# Runner: Claude Code — api-design

## Memuat skill

Salin atau tautkan folder `api-design/skills/<nama>/` ke `.claude/skills/` di repo service, atau ke `~/.claude/skills/` untuk pemakaian lintas repo. Nama skill yang dipakai: `register-format`, `erd-physical-design`, `ddl-generation`, `openapi-authoring`, `api-contract-review`.

Skill merujuk file di luar foldernya (`../../PROTOCOL.md`, `../../references/`). Salin atau tautkan seluruh `api-design/` agar rujukan itu tetap berfungsi. Jangan menyalin skill satu per satu tanpa `references/`.

Skill dijalankan di sesi utama. Gate G1 dan G2 adalah dialog langsung dengan user.

## Memuat agent (percepatan, opsional)

Salin `api-design/agents/*.md` ke `.claude/agents/`. Agent punya frontmatter `name`, `description`, dan `tools`, sehingga Claude Code bisa mengenalinya. Agent yang tersedia:
- `design-orch`: orchestrator. Dijalankan sebagai agen sesi utama (`claude --agent design-orch` atau dipilih dari daftar agen), karena butuh dialog di G1 dan G2.
- `design-intake`, `erd-writer`, `openapi-writer`, `devil-advocate`: subagen yang dipanggil `design-orch`.

DDL tidak memakai agen. Skill `ddl-generation` dijalankan di sesi utama.

## Urutan yang disarankan

1. Sesi utama menjalankan agen `design-orch` untuk satu epic, dengan input `epic`, `prd_path`, `svc`, dan `kit_path`.
2. `design-orch` menjalankan Preflight, lalu `design-intake` (subagen) membuat register.
3. G1: `design-orch` menampilkan Q di sesi utama. Jawabanmu ditulis ke register lewat `design-intake` mode revisi.
4. Setelah G1 (tanpa berhenti): `erd-writer` (subagen), cek mekanis ERD, lalu `openapi-writer` mode file (subagen, serial).
5. Verifikasi: cek mekanis OpenAPI, lalu `devil-advocate` (subagen).
6. G2: `design-orch` menampilkan paket review di sesi utama.
7. Setelah G2: `ddl-generation` di sesi utama, lalu `task-breakdown` untuk fase api-tasks.

Mode fragmen (PROTOCOL bagian 3a) memakai `openapi-writer` mode fragmen secara paralel. Mode default tidak memakainya.

## Catatan

- Belum diuji end-to-end. Verifikasi sebelum dipakai di tim.
- Subagent tidak bisa bertanya ke user. Semua pertanyaan dikumpulkan di sesi utama.
