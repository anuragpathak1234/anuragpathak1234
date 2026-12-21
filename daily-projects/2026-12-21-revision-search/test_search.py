"""Run with python3 -m unittest -v from the project directory."""

import math
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from search import Index, Note, SAMPLE, sections, tokens, vector


class SearchTests(unittest.TestCase):
    def test_sections_preserve_source_lines(self):
        text = "# Course\n## Empty\n\n## Topic\nFirst line\nSecond line\n## End"
        self.assertEqual(sections(text), [Note("Topic", 4, "First line Second line")])

    def test_punctuation_and_languages(self):
        self.assertEqual(tokens("C, C++, C# and Wi-Fi!"), ["c", "c++", "c#", "wi", "fi"])

    def test_empty_index(self):
        self.assertEqual(Index([]).search("stack"), [])

    def test_no_known_words(self):
        index = Index([Note("Memory", 1, "stack")])
        for query in ["", "???", "the and a", "volcano"]:
            with self.subTest(query=query):
                self.assertEqual(index.search(query), [])

    def test_unit_vector_by_hand(self):
        values = vector(["x", "y", "x", "unknown"], {"x": 1.5, "y": 4})
        # Counts times IDF give (3, 4), so the length is 5.
        self.assertAlmostEqual(values["x"], 0.6)
        self.assertAlmostEqual(values["y"], 0.8)
        self.assertNotIn("unknown", values)

    def test_idf_counts_sections_not_repetitions(self):
        index = Index([Note("tree", 1, "leaf leaf leaf"), Note("tree", 3, "root")])
        self.assertEqual(index.idf["tree"], 1)
        self.assertAlmostEqual(index.idf["leaf"], 1 + math.log(3 / 2))
        self.assertEqual(index.idf["root"], index.idf["leaf"])

    def test_cosine_and_explanation(self):
        index = Index([Note("stack", 1, "queue")])
        score, note, terms = index.search("STACK stack")[0]
        self.assertAlmostEqual(score, 1 / math.sqrt(2))
        self.assertEqual(terms, ["stack"])

    def test_ties_use_source_order_and_respect_limit(self):
        notes = [Note("same", 8, "text"), Note("same", 1, "text")]
        matches = Index(notes).search("text", top=1)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0][1].line, 1)

    def test_reject_nonpositive_limit(self):
        with self.assertRaises(ValueError):
            Index([]).search("stack", top=0)

    def test_demo_rankings(self):
        index = Index(sections(SAMPLE.read_text(encoding="utf-8")))
        cases = [
            ("shortest path graph", "Breadth-first search"),
            ("stack backtrack", "Depth-first search"),
            ("middle element", "Binary search"),
            ("index storage", "Database indexes"),
            ("avoid data leakage", "Train and test split"),
            ("positive predictions", "Precision and recall"),
            ("queue time slice", "CPU scheduling"),
            ("circular wait", "Deadlock"),
        ]
        for query, expected in cases:
            with self.subTest(query=query):
                self.assertEqual(index.search(query)[0][1].title, expected)

    def test_custom_file(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "example.md"
            path.write_text("## Trees\nLeaf node\n", encoding="utf-8-sig")
            result = subprocess.run(
                [sys.executable, str(SAMPLE.with_name("search.py")), "leaf", "--notes", str(path)],
                capture_output=True, text=True, check=True
            )
            self.assertIn("Trees  [example.md:1]", result.stdout)
            self.assertIn("Matched words: leaf", result.stdout)


if __name__ == "__main__":
    unittest.main()
