#!/usr/bin/env python3
"""Penggabung fragmen OpenAPI dan pemeriksa mekanis kontrak.

Dua perintah:

  merge  Gabungkan fragmen (tags, paths, components.schemas) menjadi satu file.
         Hanya dipakai pada mode fragmen. Mode satu file tidak perlu merge.
  check  Periksa satu file kontrak secara mekanis. Dipakai di kedua mode.

Pemeriksaan yang dilakukan (sesuai PROTOCOL bagian 9):
  - hanya key top-level yang diizinkan; fragmen tidak mendefinisikan parameter/response bersama
  - $ref lokal harus resolve
  - tidak ada `nullable:` atau `example:` singular di media type
  - setiap 2XX dengan content punya `examples:` (plural)
  - operationId unik; setiap tag operation dideklarasikan
  - tidak ada schema/path bentrok saat merge
  - redocly lint (opsional, dengan --lint)

Yang TIDAK diperiksa di sini (perlu penilaian atau format ERD yang belum distandarkan):
  - enum OpenAPI sama dengan ERD (lihat skill erd-physical-design, seksi 3)
  - setiap E-n punya operation (perlu register)
  - ID string duplicate dari UNIQUE ERD

Exit code: 0 lolos, 1 ada temuan, 2 kesalahan pemakaian.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML belum terpasang. Pakai tools/.venv atau pip install pyyaml.")

ALLOWED_FRAGMENT_KEYS = {"tags", "paths", "components"}
HTTP_METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}


def load(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: root bukan mapping")
    return data


def dump(data: dict, path: Path) -> None:
    with path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False, width=120)


# ---------- merge ----------

def merge(fragments_dir: Path, header_path: Path | None, out: Path) -> list[str]:
    errors: list[str] = []
    files = sorted(fragments_dir.glob("*.yaml"))
    if not files:
        return [f"tidak ada fragmen *.yaml di {fragments_dir}"]

    tags: dict[str, dict] = {}
    paths: dict[str, dict] = {}
    schemas: dict[str, dict] = {}
    owner_path: dict[str, str] = {}
    owner_schema: dict[str, str] = {}

    for f in files:
        frag = load(f)
        extra = set(frag) - ALLOWED_FRAGMENT_KEYS
        if extra:
            errors.append(f"{f.name}: key top-level tidak diizinkan: {sorted(extra)}")
        comps = frag.get("components") or {}
        if set(comps) - {"schemas"}:
            errors.append(
                f"{f.name}: components hanya boleh schemas, ditemukan {sorted(set(comps) - {'schemas'})}"
            )

        for t in frag.get("tags") or []:
            name = t.get("name")
            if name in tags and tags[name] != t:
                errors.append(f"{f.name}: tag '{name}' bentrok dengan definisi lain")
            tags.setdefault(name, t)

        for p, item in (frag.get("paths") or {}).items():
            if p in paths:
                errors.append(f"{f.name}: path '{p}' sudah dipakai {owner_path[p]}")
            else:
                paths[p] = item
                owner_path[p] = f.name

        for s, schema in (comps.get("schemas") or {}).items():
            if s in schemas:
                errors.append(f"{f.name}: schema '{s}' sudah dipakai {owner_schema[s]}")
            else:
                schemas[s] = schema
                owner_schema[s] = f.name

    if errors:
        return errors

    header: dict = {}
    if header_path:
        header = load(header_path)
        if "paths" in header or "tags" in header:
            return [f"{header_path.name}: header hanya boleh openapi, info, servers, components"]

    doc: dict = {}
    doc["openapi"] = header.get("openapi", "3.1.0")
    doc["info"] = header.get("info", {"title": "API", "version": "1.0.0"})
    if "servers" in header:
        doc["servers"] = header["servers"]
    doc["tags"] = list(tags.values())
    doc["paths"] = paths
    comp: dict = {}
    for k, v in (header.get("components") or {}).items():
        comp[k] = v  # parameters/responses bersama dari header
    comp["schemas"] = schemas
    doc["components"] = comp

    dump(doc, out)
    return []


# ---------- check ----------

def iter_refs(node, trail=""):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "$ref" and isinstance(v, str):
                yield trail, v
            else:
                yield from iter_refs(v, f"{trail}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from iter_refs(v, f"{trail}/{i}")


def resolve_local(doc: dict, ref: str) -> bool:
    if not ref.startswith("#/"):
        return True  # ref eksternal tidak diperiksa di sini
    cur = doc
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return False
    return True


def check(path: Path, lint: bool, fragment: bool = False, header: Path | None = None,
          erd: Path | None = None) -> list[str]:
    errors: list[str] = []
    infos: list[str] = []
    try:
        doc = load(path)
    except (yaml.YAMLError, ValueError) as exc:
        return [f"file tidak bisa di-parse sebagai YAML: {exc}"]
    if erd:
        erd_errs, erd_infos = enum_report(erd, doc)
        errors.extend(erd_errs)
        infos.extend(erd_infos)
    if header:
        # ref ke parameter/response bersama ada di header, bukan di fragmen
        h = load(header)
        doc = {**doc, "components": {**(doc.get("components") or {}), **{k: v for k, v in (h.get("components") or {}).items() if k != "schemas"}}}

    if fragment:
        extra = set(doc) - ALLOWED_FRAGMENT_KEYS
        if extra:
            errors.append(f"fragmen punya key top-level tidak diizinkan: {sorted(extra)}")
    else:
        for key in ("openapi", "info", "paths"):
            if key not in doc:
                errors.append(f"key wajib tidak ada: {key}")
        if not str(doc.get("openapi", "")).startswith("3.1"):
            errors.append(f"openapi harus 3.1.x, ditemukan {doc.get('openapi')!r}")

    declared_tags = {t.get("name") for t in doc.get("tags") or []}
    op_ids: dict[str, str] = {}

    for trail, ref in iter_refs(doc):
        if not resolve_local(doc, ref):
            errors.append(f"$ref tidak resolve: {ref} (di {trail})")

    if "nullable" in _flatten_keys(doc):
        errors.append("ditemukan `nullable:`; pakai type: [T, \"null\"]")

    for p, item in (doc.get("paths") or {}).items():
        for method, op in (item or {}).items():
            if method not in HTTP_METHODS or not isinstance(op, dict):
                continue
            where = f"{method.upper()} {p}"
            oid = op.get("operationId")
            if not oid:
                errors.append(f"{where}: operationId tidak ada")
            elif oid in op_ids:
                errors.append(f"operationId '{oid}' dipakai ganda ({op_ids[oid]} dan {where})")
            else:
                op_ids[oid] = where
            for t in op.get("tags") or []:
                if t not in declared_tags:
                    errors.append(f"{where}: tag '{t}' tidak dideklarasikan")
            for code, resp in (op.get("responses") or {}).items():
                if not isinstance(resp, dict):
                    continue
                content = resp.get("content") or {}
                for mt_name, mt in content.items():
                    if not isinstance(mt, dict):
                        continue
                    if "example" in mt:
                        errors.append(f"{where} {code} {mt_name}: `example:` singular, pakai `examples:`")
                    if str(code).startswith("2") and "examples" not in mt:
                        errors.append(f"{where} {code} {mt_name}: 2XX tanpa `examples:`")

    if lint and not fragment:
        lint_errs, lint_infos = run_lint(path)
        errors.extend(lint_errs)
        infos.extend(lint_infos)
    for info in infos:
        print(f"  i {info}")
    return errors


def _flatten_keys(node, acc=None):
    acc = set() if acc is None else acc
    if isinstance(node, dict):
        for k, v in node.items():
            acc.add(k)
            _flatten_keys(v, acc)
    elif isinstance(node, list):
        for v in node:
            _flatten_keys(v, acc)
    return acc


# ---------- enum ERD vs OpenAPI ----------

VALUE = re.compile(r"'([^']*)'")
CHANGE_MARK = re.compile(r"\b(breaking|additive)\b", re.IGNORECASE)


def parse_erd_enums(erd: Path) -> list[dict]:
    """Baca enum dari baris CHECK `kolom IN ('A','B')` di Constraint List.

    Hanya baris tabel Constraint List yang dipakai (kolom: tabel | CHECK | definisi | keterangan).
    Baris yang ditandai Breaking/Additive di keterangan adalah catatan perubahan, dilewati.
    Jika kolom + nilai muncul dua kali, yang pertama dipakai.
    """
    enums: list[dict] = []
    seen: set[str] = set()
    for raw in erd.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 3 or cells[1].upper() != "CHECK":
            continue
        definition = cells[2]
        note = cells[3] if len(cells) > 3 else ""
        if CHANGE_MARK.search(note):
            continue
        m = re.search(r"(\w+)\s+IN\s*\(([^)]*)\)", definition, re.IGNORECASE)
        if not m:
            continue
        column, raw_vals = m.group(1), m.group(2)
        values = VALUE.findall(raw_vals)
        if not values:
            continue
        name = f"{cells[0]}.{column}"
        if name in seen:
            continue
        seen.add(name)
        enums.append({"name": name, "values": values, "exposed": True})
    return enums


def collect_oas_enums(node, trail: str = "", out: list | None = None) -> list:
    out = [] if out is None else out
    if isinstance(node, dict):
        if isinstance(node.get("enum"), list):
            out.append((trail, node["enum"]))
        for k, v in node.items():
            collect_oas_enums(v, f"{trail}/{k}", out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            collect_oas_enums(v, f"{trail}/{i}", out)
    return out


def enum_report(erd: Path, doc: dict) -> tuple[list[str], list[str]]:
    """Bandingkan enum ERD dengan enum OpenAPI. Mengembalikan (errors, infos)."""
    errors: list[str] = []
    infos: list[str] = []
    enums = parse_erd_enums(erd)
    oas = collect_oas_enums(doc)
    used: set[int] = set()

    for e in enums:
        name, vals = e["name"], e["values"]
        if not vals:
            errors.append(f"enum ERD `{name}` tidak punya nilai")
            continue
        if not e["exposed"]:
            continue

        exact = [i for i, (_, v) in enumerate(oas) if v == vals]
        if exact:
            used.update(exact)
            continue

        overlap = [
            (len(set(v) & set(vals)), i) for i, (_, v) in enumerate(oas) if set(v) & set(vals)
        ]
        if overlap:
            _, i = max(overlap)
            where, v = oas[i]
            used.add(i)
            miss = [x for x in vals if x not in v]
            extra = [x for x in v if x not in vals]
            if not miss and not extra:
                detail = "urutan nilai berbeda"
            else:
                detail = f"kurang {miss}, lebih {extra}"
            errors.append(f"enum ERD `{name}` berbeda dengan OAS {where}: {detail}")
        else:
            errors.append(
                f"enum ERD `{name}` {vals} tidak punya padanan di OAS. "
                "Tambahkan ke kontrak, atau tandai `API: tidak` bila tidak dipakai API"
            )

    for i, (where, v) in enumerate(oas):
        if i not in used:
            infos.append(
                f"enum OAS di {where} tidak cocok dengan ERD mana pun: {v}. "
                "Wajar bila hasil olahan; pastikan Sumber Data menjelaskannya"
            )
    return errors, infos


ERD_SECTIONS = [
    "1. Entity Analysis",
    "2. Adjustment Report",
    "3. New Entity Specification",
    "4. ERD Delta Diagram",
    "5. Data Dictionary",
    "6. Index Plan",
    "7. Constraint List",
    "8. Storage Decision",
]
ERD_OPTIONAL = ["9. StarRocks", "10. CDC"]


def erd_check(erd: Path) -> tuple[list[str], list[str]]:
    """Cek mekanis dokumen ERD delta (PROTOCOL bagian 9, cek ERD). Mengembalikan (errors, infos)."""
    errors: list[str] = []
    infos: list[str] = []
    if not erd.is_file():
        return [f"dokumen ERD tidak ada: {erd}"], infos

    text = erd.read_text(encoding="utf-8")
    headings = [h.strip() for h in re.findall(r"^##+\s+(.+)$", text, re.MULTILINE)]

    for sec in ERD_SECTIONS:
        if not any(h.startswith(sec) for h in headings):
            errors.append(f"seksi wajib tidak ada atau judulnya berbeda: `{sec}` (tulis `N/A — alasan` bila tidak berlaku)")

    for opt in ERD_OPTIONAL:
        if any(h.startswith(opt) for h in headings):
            infos.append(f"seksi opsional terisi: `{opt}`")

    if "Constraint List" in text and not re.search(r"^\|\s*\S+\s*\|\s*CHECK\s*\|", text, re.MULTILINE | re.IGNORECASE):
        infos.append("Constraint List tidak punya baris CHECK; wajar bila epic tidak punya enum")

    enums = parse_erd_enums(erd)
    infos.append(f"enum terbaca dari Constraint List: {len(enums)}")
    for e in enums:
        if len(e["values"]) != len(set(e["values"])):
            errors.append(f"enum ERD `{e['name']}` punya nilai ganda: {e['values']}")

    tables = re.findall(r"^\|\s*(\S+)\s*\|\s*CHECK", text, re.MULTILINE | re.IGNORECASE)
    if not tables and re.search(r"IN\s*\(", text):
        errors.append("ada `IN (...)` di dokumen tetapi tidak ada baris CHECK yang terbaca di Constraint List")
    return errors, infos


def run_lint(path: Path) -> tuple[list[str], list[str]]:
    """Jalankan redocly lint. Mengembalikan (errors, infos).

    Redocly keluar dengan kode non-zero juga untuk pelanggaran aturan (mis. no-empty-servers),
    jadi kode keluar tidak dipakai. Hanya kegagalan parse yang dianggap error. Pelanggaran aturan
    dicatat sebagai info, karena belum ada standar penulisan lint.
    """
    exe = shutil.which("npx")
    if not exe:
        return ["npx tidak ditemukan di PATH; redocly lint tidak bisa dijalankan"], []
    res = subprocess.run(
        [exe, "--yes", "@redocly/cli", "lint", str(path), "--format=stylish"],
        capture_output=True, text=True,
    )
    out = (res.stdout + res.stderr)
    if "Failed to parse" in out or "validated in" not in out:
        return ["redocly tidak bisa mem-parse file:"] + out.strip().splitlines()[-20:], []
    infos = [ln.strip() for ln in out.splitlines() if " error " in ln or " warning " in ln]
    return [], [f"redocly: {ln}" for ln in infos]


# ---------- main ----------

def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    m = sub.add_parser("merge", help="gabungkan fragmen menjadi satu file")
    m.add_argument("--fragments", required=True, type=Path)
    m.add_argument("--header", type=Path, help="openapi, info, servers, components (parameters/responses bersama)")
    m.add_argument("--out", required=True, type=Path)

    c = sub.add_parser("check", help="periksa satu file kontrak")
    c.add_argument("file", type=Path)
    c.add_argument("--lint", action="store_true", help="jalankan redocly lint juga (hanya file lengkap)")
    c.add_argument("--fragment", action="store_true", help="file adalah fragmen: hanya tags, paths, components.schemas")
    c.add_argument("--header", type=Path, help="OAS acuan untuk memeriksa ref ke parameter/response bersama (dengan --fragment)")
    c.add_argument("--erd", type=Path, help="dokumen ERD (erd-output) untuk mencocokkan enum")

    e = sub.add_parser("erd-check", help="cek mekanis dokumen ERD sebelum OpenAPI ditulis")
    e.add_argument("file", type=Path)

    args = ap.parse_args(argv)

    if args.cmd == "merge":
        errs = merge(args.fragments, args.header, args.out)
        target = args.out
    elif args.cmd == "erd-check":
        if not args.file.exists():
            print(f"file tidak ditemukan: {args.file}", file=sys.stderr)
            return 2
        errs, infos = erd_check(args.file)
        for i in infos:
            print(f"  i {i}")
        target = args.file
    else:
        if not args.file.exists():
            print(f"file tidak ditemukan: {args.file}", file=sys.stderr)
            return 2
        errs = check(args.file, args.lint, args.fragment, args.header, args.erd)
        target = args.file

    if errs:
        print(f"GAGAL ({args.cmd}) {target}: {len(errs)} temuan")
        for e in errs:
            print(f"  - {e}")
        return 1
    print(f"LOLOS ({args.cmd}) {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
