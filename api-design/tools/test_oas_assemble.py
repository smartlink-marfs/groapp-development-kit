"""Uji regresi untuk oas_assemble.py.

Jalankan dari folder tools/:
    .venv/bin/python -m unittest test_oas_assemble -v
"""

import tempfile
import unittest
from pathlib import Path

import oas_assemble as oa

VALID_FRAGMENT = """\
tags:
  - name: Demo
    description: demo
paths:
  /svc/v1/demo:
    get:
      operationId: getDemo
      tags: [Demo]
      parameters:
        - $ref: "#/components/parameters/Authorization"
      responses:
        "200":
          description: ok
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/DemoItem"
              examples:
                default:
                  value: {id: "x"}
components:
  schemas:
    DemoItem:
      type: object
      properties:
        status: {type: [string, "null"]}
"""

HEADER = """\
components:
  parameters:
    Authorization:
      name: Authorization
      in: header
"""


class OasAssembleTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.frag_dir = self.tmp / "frag"
        self.frag_dir.mkdir()
        (self.frag_dir / "a.yaml").write_text(VALID_FRAGMENT, encoding="utf-8")
        self.header = self.tmp / "hdr.yaml"
        self.header.write_text(HEADER, encoding="utf-8")
        self.out = self.tmp / "out.yaml"

    def tearDown(self):
        self._tmp.cleanup()

    def test_merge_valid_fragment_passes_and_check_passes(self):
        errs = oa.merge(self.frag_dir, self.header, self.out)
        self.assertEqual(errs, [])
        self.assertEqual(oa.check(self.out, lint=False), [])

    def test_merge_rejects_duplicate_path_and_schema(self):
        (self.frag_dir / "b.yaml").write_text(VALID_FRAGMENT, encoding="utf-8")
        errs = oa.merge(self.frag_dir, self.header, self.out)
        self.assertTrue(any("path '/svc/v1/demo' sudah dipakai" in e for e in errs))
        self.assertTrue(any("schema 'DemoItem' sudah dipakai" in e for e in errs))
        self.assertFalse(self.out.exists())

    def test_check_flags_singular_example_and_missing_2xx_examples(self):
        oa.merge(self.frag_dir, self.header, self.out)
        bad = self.tmp / "bad.yaml"
        bad.write_text(self.out.read_text(encoding="utf-8").replace("examples:", "example:"), encoding="utf-8")
        errs = oa.check(bad, lint=False)
        self.assertTrue(any("`example:` singular" in e for e in errs))
        self.assertTrue(any("2XX tanpa `examples:`" in e for e in errs))

    def test_fragment_ref_resolves_only_with_header(self):
        frag = self.frag_dir / "a.yaml"
        self.assertEqual(oa.check(frag, lint=False, fragment=True, header=self.header), [])
        errs = oa.check(frag, lint=False, fragment=True)
        self.assertTrue(any("$ref tidak resolve" in e and "Authorization" in e for e in errs))


ERD_TEMPLATE = """\
# Judul

### Attributes

| Column | Type | Nullable | Default | Notes |
|---|---|---|---|---|
| report_type | VARCHAR(32) | NOT NULL | — | CHECK IN ('TRIAL_BALANCE','PROFIT_LOSS') |

### Constraint List

| Table | Constraint Type | Definition | Behavior |
|---|---|---|---|
| snapshots | CHECK | report_type IN ('TRIAL_BALANCE', 'PROFIT_LOSS') | Jenis laporan |
| snapshots | CHECK | status IN ('OLD') | Breaking: nilai lama dihapus |
"""


def _oas_with_enum(values):
    return {
        "openapi": "3.1.0",
        "info": {"title": "t", "version": "1"},
        "paths": {},
        "components": {"schemas": {"S": {"type": "string", "enum": values}}},
    }


class EnumErdTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.erd = Path(self._tmp.name) / "erd.md"
        self.erd.write_text(ERD_TEMPLATE, encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def test_exact_match_passes(self):
        errs, _ = oa.enum_report(self.erd, _oas_with_enum(["TRIAL_BALANCE", "PROFIT_LOSS"]))
        self.assertEqual(errs, [])

    def test_missing_value_is_reported(self):
        errs, _ = oa.enum_report(self.erd, _oas_with_enum(["TRIAL_BALANCE"]))
        self.assertTrue(any("kurang ['PROFIT_LOSS']" in e for e in errs))

    def test_order_difference_is_reported(self):
        errs, _ = oa.enum_report(self.erd, _oas_with_enum(["PROFIT_LOSS", "TRIAL_BALANCE"]))
        self.assertTrue(any("urutan nilai berbeda" in e for e in errs))

    def test_breaking_row_is_ignored(self):
        # snapshots.status hanya ada sebagai baris Breaking; tidak boleh jadi enum final
        errs, _ = oa.enum_report(self.erd, _oas_with_enum(["TRIAL_BALANCE", "PROFIT_LOSS"]))
        self.assertFalse(any("snapshots.status" in e for e in errs))

    def test_enum_not_in_oas_is_error_when_no_overlap(self):
        # tambahan ERD tanpa padanan sama sekali di OAS harus dilaporkan
        self.erd.write_text(
            self.erd.read_text(encoding="utf-8")
            + "| internal | CHECK | flag IN ('A','B') | Tidak ada di OAS |\n",
            encoding="utf-8",
        )
        errs, _ = oa.enum_report(self.erd, _oas_with_enum(["TRIAL_BALANCE", "PROFIT_LOSS"]))
        self.assertTrue(any("internal.flag" in e and "tidak punya padanan" in e for e in errs))

    def test_unmatched_oas_enum_is_info_not_error(self):
        errs, infos = oa.enum_report(self.erd, _oas_with_enum(["X", "Y"]))
        self.assertTrue(any("tidak punya padanan" in e for e in errs))
        self.assertTrue(any("tidak cocok dengan ERD mana pun" in i for i in infos))


FULL_ERD = "\n".join(
    [
        "# Delta",
        "## 1. Entity Analysis", "x",
        "## 2. Adjustment Report", "x",
        "## 3. New Entity Specification", "x",
        "## 4. ERD Delta Diagram", "x",
        "## 5. Data Dictionary", "x",
        "## 6. Index Plan", "x",
        "## 7. Constraint List", "",
        "| Table | Constraint Type | Definition | Behavior |",
        "|---|---|---|---|",
        "| snapshots | CHECK | report_type IN ('TRIAL_BALANCE', 'PROFIT_LOSS') | Jenis laporan |",
        "## 8. Storage Decision", "x",
        "",
    ]
)


class LintBehaviorTest(unittest.TestCase):
    """Lint hanya menggagalkan saat parse gagal. Pelanggaran aturan gaya tidak."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_unparseable_yaml_is_error_not_crash(self):
        bad = self.dir / "bad.yaml"
        bad.write_text("openapi: 3.1.0\npaths:\n  /a:\n    get: {\n", encoding="utf-8")
        errs = oa.check(bad, lint=False)
        self.assertTrue(any("tidak bisa di-parse" in e for e in errs))

    def test_run_lint_style_only_is_not_error(self):
        from unittest import mock
        out = "validating x.yaml...\nx.yaml:\n  1:1  error    no-empty-servers  Servers must be present.\n\nx.yaml: validated in 10ms\n\n❌ Validation failed with 1 error.\n"
        fake = mock.Mock(returncode=1, stdout=out, stderr="")
        with mock.patch.object(oa.shutil, "which", return_value="/usr/bin/npx"), \
             mock.patch.object(oa.subprocess, "run", return_value=fake):
            errs, infos = oa.run_lint(self.dir / "x.yaml")
        self.assertEqual(errs, [])
        self.assertTrue(any("no-empty-servers" in i for i in infos))

    def test_run_lint_parse_failure_is_error(self):
        from unittest import mock
        out = "Failed to parse API description at x.yaml:\n  - unexpected end of the stream\n"
        fake = mock.Mock(returncode=1, stdout=out, stderr="")
        with mock.patch.object(oa.shutil, "which", return_value="/usr/bin/npx"), \
             mock.patch.object(oa.subprocess, "run", return_value=fake):
            errs, _ = oa.run_lint(self.dir / "x.yaml")
        self.assertTrue(any("tidak bisa mem-parse" in e for e in errs))


class ErdCheckTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = Path(self._tmp.name) / "erd.md"

    def tearDown(self):
        self._tmp.cleanup()

    def _write(self, text):
        self.path.write_text(text, encoding="utf-8")

    def test_full_document_passes(self):
        self._write(FULL_ERD)
        errs, infos = oa.erd_check(self.path)
        self.assertEqual(errs, [])
        self.assertTrue(any("enum terbaca dari Constraint List: 1" in i for i in infos))

    def test_missing_section_is_error(self):
        self._write(FULL_ERD.replace("## 5. Data Dictionary", "## 5. Dict"))
        errs, _ = oa.erd_check(self.path)
        self.assertTrue(any("5. Data Dictionary" in e for e in errs))

    def test_optional_sections_are_not_required(self):
        self._write(FULL_ERD)
        errs, infos = oa.erd_check(self.path)
        self.assertFalse(any("StarRocks" in e or "CDC" in e for e in errs))
        self.assertFalse(any("StarRocks" in i for i in infos))

    def test_duplicate_enum_value_is_error(self):
        self._write(FULL_ERD.replace("'PROFIT_LOSS')", "'PROFIT_LOSS','PROFIT_LOSS')"))
        errs, _ = oa.erd_check(self.path)
        self.assertTrue(any("nilai ganda" in e for e in errs))

    def test_missing_file_is_error(self):
        errs, _ = oa.erd_check(Path(self._tmp.name) / "absen.md")
        self.assertTrue(any("tidak ada" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
