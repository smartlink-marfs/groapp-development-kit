# groapp-development-kit

Development kit untuk standar pengembangan groapp yang **agnostik terhadap harness** (Claude Code, Codex, Pi, atau lainnya).

## Struktur

Setiap capability adalah folder mandiri. Rekan bisa mengambil satu folder tanpa folder lain.

```
groapp-development-kit/
├── bitbucket-review/          ← capability: review komentar Bitbucket PR
│   ├── README.md, PROTOCOL.md, SETUP.md
│   ├── templates/             ← format laporan dan template reply
│   ├── agents/                ← opsional, hanya percepatan
│   └── runners/               ← pemetaan per harness
├── jk-usage/                  ← capability: token usage JK Work
├── api-design/                ← capability: register, ERD, DDL, OpenAPI
├── api-tasks/                 ← capability: breakdown task implementasi API
├── docs/                      ← bahan keputusan desain
└── AGENTS.md, CLAUDE.md
```

Rencana lengkap (folder `shared/`, `skills/`, dan `scripts/install.sh`) ada di [docs/structure-considerations.md](docs/structure-considerations.md). Bagian itu belum diimplementasikan.

## Prinsip

- **Satu capability, satu folder.** Aturan, template, agent, dan adapter untuk satu capability berada di satu tempat.
- **Skill tidak wajib agent.** Setiap skill harus bisa jalan di sesi utama; subagent hanya dipakai bila harness mendukung.
- **Aturan hanya di `PROTOCOL.md` capability.** Agent dan adapter merujuk ke sana, tidak menyalin.

## Capability

| Capability | Protokol | Runner | Status |
|---|---|---|---|
| Bitbucket PR review | [bitbucket-review/PROTOCOL.md](bitbucket-review/PROTOCOL.md) | [bitbucket-review/runners/](bitbucket-review/runners/README.md) | protokol siap; skill belum dibuat |
| Token usage JK Work | [jk-usage/](jk-usage/README.md) | [jk-usage/runners/](jk-usage/runners/README.md) | siap |
| API design (register, ERD, DDL, OpenAPI) | [api-design/PROTOCOL.md](api-design/PROTOCOL.md) | [api-design/runners/](api-design/runners/README.md) | skill dan adapter ditulis; belum diuji end-to-end; poin terbuka di PROTOCOL |
| API tasks (breakdown task implementasi) | [api-tasks/PROTOCOL.md](api-tasks/PROTOCOL.md) | [api-tasks/runners/](api-tasks/runners/README.md) | skill dan adapter ditulis; belum diuji end-to-end; poin terbuka di PROTOCOL |

## Memelihara kit

- Ubah aturan hanya di `PROTOCOL.md` capability terkait. Jangan menyalin aturan ke adapter atau agent.
- Tambah capability baru: buat folder `<nama>/` dengan struktur yang sama, lalu daftarkan di tabel di atas.
- Endpoint Bitbucket berubah: perbarui `bitbucket-review/PROTOCOL.md` bagian 8 dan catat bukti verifikasinya.
