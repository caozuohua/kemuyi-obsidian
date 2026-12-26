import json
from pathlib import Path
import tempfile
import unittest
from scripts.check_vault import validate, markup_lines, table_width

NOTE = """# A
## 核心规则
| A | B |
| --- | --- |
| 1 | 2 |
## 易错点
Example.
## 关联节点
[[科目一总览]]
## 校对依据
[官方](https://example.gov.cn/a)
> 核对日期：2026-12-25
"""


class VaultChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "nodes").mkdir()
        (self.root / "data").mkdir()
        self.note = self.root / "nodes/A.md"
        self.note.write_text(NOTE, encoding="utf8")
        self.moc = self.root / "科目一总览.md"
        self.moc.write_text("# MOC\n[[A]]\n", encoding="utf8")
        self.index = self.root / "data/node-index.json"
        self.rows = [{"id":"a", "category":"traffic", "path":"nodes/A.md", "review_status":"source-linked"}]
        self.update_index()

    def update_index(self):
        self.index.write_text(json.dumps({"schema_version":1, "nodes":self.rows}), encoding="utf8")

    def check_error(self, snippet):
        errors, _ = validate(self.root)
        self.assertTrue(any(snippet in e for e in errors), errors)

    def change(self, old, new):
        self.note.write_text(NOTE.replace(old,new), encoding="utf8")

    def test_minimal_valid(self):
        errors, stats = validate(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(stats["nodes"], 1)
        self.assertEqual(stats["wikilinks"], 2)

    def test_unresolved_wikilink(self):
        self.change("[[科目一总览]]","[[缺失]]")
        self.check_error("unresolved")

    def test_self_link(self):
        self.change("[[科目一总览]]","[[A]]")
        self.check_error("self wikilink")

    def test_path_alias(self):
        self.moc.write_text("# MOC\n[[nodes/A.md#核心规则|别名]]\n", encoding="utf8")
        self.assertEqual(validate(self.root)[0], [])

    def test_orphan_moc(self):
        self.moc.write_text("# MOC\n", encoding="utf8")
        self.check_error("absent from MOC")

    def test_malformed_table(self):
        self.change("| 1 | 2 |", "| 1 |")
        self.check_error("table has")

    def test_escaped_pipe(self):
        self.change("| 1 | 2 |", r"| 1\|2 | 3 |")
        self.assertEqual(validate(self.root)[0], [])

    def test_missing_evidence(self):
        self.change("[官方](https://example.gov.cn/a)", "no source")
        self.check_error("missing source")

    def test_invalid_date(self):
        self.change("2026-12-25","2026-13-40")
        self.check_error("invalid review date")

    def test_absent_metadata(self):
        self.rows.clear()
        self.update_index()
        self.check_error("not indexed")

    def test_duplicate_id_path(self):
        self.rows.append(self.rows[0].copy())
        self.update_index()
        self.check_error("duplicate node id")
        self.check_error("duplicate indexed path")

    def test_nonexistent_index_path(self):
        self.rows[0]["path"]="nodes/Missing.md"
        self.update_index()
        self.check_error("not a knowledge node")

    def test_status_mismatch(self):
        self.change("Example.", "尚未逐条验证内容。")
        self.check_error("contradicts pending note")

    def test_pending_without_date(self):
        self.change("> 核对日期：2026-12-25", "> 待逐图核查。")
        self.rows[0]["review_status"] = "needs-review"
        self.update_index()
        self.assertEqual(validate(self.root)[0], [])

    def test_invalid_category(self):
        self.rows[0]["category"]="bad"
        self.update_index()
        self.check_error("invalid category")

    def test_broken_markdown_link(self):
        self.change("Example.", "[missing](x.md)")
        self.check_error("missing local link")

    def test_code_fence_not_interpreted(self):
        self.change("Example.", "```markdown\n[[not-existing]]\n```")
        self.assertEqual(validate(self.root)[0], [])

    def test_missing_image(self):
        self.change("Example.", "![标志](images/missing.png)")
        self.check_error("missing local link")

    def test_nested_note_must_be_indexed(self):
        nested = self.root / "nodes/signs"
        nested.mkdir()
        (nested / "B.md").write_text(NOTE, encoding="utf8")
        self.check_error("not indexed")

    def test_missing_index(self):
        self.index.unlink()
        self.check_error("invalid or missing index")


if __name__ == "__main__":
    unittest.main()
