"""Cross-check learning material, not only the validator fixtures."""
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Learning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        index = json.loads((ROOT / "data/node-index.json").read_text("utf8"))
        cls.notes = {Path(row["path"]).stem: (ROOT / row["path"]).read_text("utf8")
                     for row in index["nodes"]}
        cls.readme = (ROOT / "README.md").read_text("utf8")

    def test_every_note_reachable_without_overview(self):
        edges = {name: set(re.findall(r"\[\[(.*?)\]\]", text)) & self.notes.keys()
                 for name, text in self.notes.items()}
        for start in self.notes:
            seen, todo = set(), [start]
            while todo:
                current = todo.pop()
                if current not in seen:
                    seen.add(current)
                    todo.extend(edges[current] - seen)
            self.assertEqual(set(self.notes) - seen, set(), start)

    def test_navigation_and_counts(self):
        overview = (ROOT / "科目一总览.md").read_text("utf8")
        self.assertEqual(len(re.findall(r"^## .+", overview, re.M)), 7)
        self.assertIn(f"{len(self.notes)} 个双链节点", self.readme)
        self.assertGreaterEqual(len(self.notes), 64)

    def test_inline_questions_and_answers(self):
        questions = set()
        for name, text in self.notes.items():
            if "## 原创情景自测" not in text or name == "易错题型":
                continue
            with self.subTest(name=name):
                body = text.split("## 原创情景自测", 1)[1].split("## 关联节点")[0]
                prompt, answer = body.split("> [!tip]- 展开答案与理由")
                self.assertTrue(prompt.strip().endswith("？"))
                self.assertRegex(answer.strip(), r"^> .+。")
                self.assertNotIn(prompt, questions)
                questions.add(prompt)
        table = self.notes["易错题型"].split("## 原创情景自测", 1)[1]
        examples = [row for row in table.splitlines() if row.startswith("|") and "[[" in row]
        self.assertEqual(len(examples), 8)
        self.assertGreaterEqual(len(questions), 36)
        self.assertIn(f"共 {len(questions) + len(examples)} 道原创情景自测", self.readme)
