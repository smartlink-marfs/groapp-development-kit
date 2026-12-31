# Tools — api-design

Script pemeriksaan mekanis untuk fase OpenAPI. Aturan ada di [PROTOCOL.md](../PROTOCOL.md) bagian 3a dan 9.

## Isi

| File | Fungsi |
|---|---|
| `oas_assemble.py` | `erd-check` memeriksa dokumen ERD sebelum OpenAPI ditulis. `merge` menggabungkan fragmen (mode fragmen). `check` memeriksa satu file kontrak. |
| `test_oas_assemble.py` | Uji regresi untuk script di atas. |

## Setup

Dependensi hanya PyYAML, dipasang di venv lokal (`.venv/` tidak ikut git):

```
cd api-design/tools
python3 -m venv .venv
.venv/bin/pip install pyyaml
```

Lint memakai `npx @redocly/cli` (tanpa instalasi global). Dipanggil lewat `check --lint`. Hanya kegagalan parse yang menggagalkan; pelanggaran aturan gaya dicetak sebagai info, karena belum ada standar penulisan lint.

## Perintah

Gabung fragmen (hanya mode fragmen):

```
.venv/bin/python oas_assemble.py merge \
  --fragments specs/{epic}/_work/oas-fragments \
  --header docs/openapi/{svc-acuan}.openapi.yaml \
  --out docs/openapi/{epic}.openapi.yaml
```

Periksa dokumen ERD (sebelum OpenAPI, PROTOCOL bagian 2b):

```
.venv/bin/python oas_assemble.py erd-check migrations/erd-output/{epic}/{svc}.md
```

Memeriksa 8 seksi wajib dengan judul yang sama, seksi 9 dan 10 opsional, dan nilai duplikat di enum. Enum yang terbaca dicetak sebagai info.

Periksa file lengkap (kedua mode, setelah file akhir jadi):

```
.venv/bin/python oas_assemble.py check docs/openapi/{epic}.openapi.yaml --lint
```

Periksa satu fragmen (sebelum merge):

```
.venv/bin/python oas_assemble.py check specs/{epic}/_work/oas-fragments/{kelompok}.yaml \
  --fragment --header docs/openapi/{svc-acuan}.openapi.yaml
```

Exit code: `0` lolos, `1` ada temuan, `2` kesalahan pemakaian.

## Uji

```
cd api-design/tools
.venv/bin/python -m unittest test_oas_assemble -v
```

## Yang diperiksa

ERD (`erd-check`):
- 8 seksi wajib ada dengan judul yang sama. Seksi 9 dan 10 opsional.
- Enum CHECK di Constraint List tidak punya nilai ganda.
- Ada `IN (...)` tapi tidak ada baris CHECK yang terbaca.

OpenAPI (`check`):
- Fragmen hanya boleh punya `tags`, `paths`, `components.schemas`.
- Path dan schema tidak bentrok saat merge.
- `$ref` lokal resolve. Ref ke parameter atau response bersama dicek terhadap `--header`.
- Tidak ada `nullable:` atau `example:` singular.
- Setiap 2XX punya `examples:`.
- `operationId` unik, dan setiap tag operation dideklarasikan.

## Yang tidak diperiksa di sini

- Enum OpenAPI sama dengan ERD (`--erd`). Nilai ERD dibaca dari baris CHECK `IN (...)` di Constraint List. Enum ERD tanpa padanan di OpenAPI dilaporkan sebagai error; enum OpenAPI tanpa padanan hanya info.
- Setiap E-n punya operation. Butuh register.
- ID string duplicate dari UNIQUE ERD.
