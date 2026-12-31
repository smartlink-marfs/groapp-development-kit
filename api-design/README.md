# api-design

Dari register hasil analisa PRD sampai kontrak OpenAPI dibekukan: ERD, DDL, dan OpenAPI.

- Aturan: [PROTOCOL.md](PROTOCOL.md)
- Skill: [register-format](skills/register-format/SKILL.md), [erd-physical-design](skills/erd-physical-design/SKILL.md), [ddl-generation](skills/ddl-generation/SKILL.md), [openapi-authoring](skills/openapi-authoring/SKILL.md), [api-contract-review](skills/api-contract-review/SKILL.md)
- Agent: [design-orch](agents/design-orch.md) (orchestrator, dijalankan sesi utama), dengan subagen [design-intake](agents/design-intake.md), [erd-writer](agents/erd-writer.md), [openapi-writer](agents/openapi-writer.md), [devil-advocate](agents/devil-advocate.md)
- Runner: [runners/](runners/README.md)

Gate: G1 (jawab Q), G2 (review ERD dan OpenAPI bersama, kontrak dibekukan).
Alur fase 2 (ERD → cek ERD → OpenAPI) berjalan tanpa jeda. Lihat PROTOCOL bagian 2.
