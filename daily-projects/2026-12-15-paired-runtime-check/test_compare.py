import unittest
from decimal import Decimal
from io import StringIO
from pathlib import Path

from compare import milliseconds, pair_runs, read_runs, report

HEADER = "case_id,version,elapsed\n"


def csv_input(*rows):
    return StringIO(HEADER + "\n".join(rows))


class RuntimeTests(unittest.TestCase):
    def test_mixed_units_are_exact(self):
        for text in (" 0.0085 s ", "8.5MS", "8500us"):
            with self.subTest(text=text):
                self.assertEqual(milliseconds(text), Decimal("8.5"))
        self.assertEqual(milliseconds("0 ms"), 0)

    def test_reject_bad_measurements(self):
        for text in ("", "7", "-1 ms", "NaN s", "2 minutes", "timeout", "1s extra"):
            with self.subTest(text=text):
                self.assertIsNone(milliseconds(text))

    def test_bad_rows_do_not_create_cases(self):
        data = csv_input(",after,3 ms", "a,old,9ms", "b,before",
                         "c,after,5 ms,extra", "d,before,timeout")
        self.assertEqual(read_runs(data), ({}, 5, 0))

    def test_equivalent_copies_count_once(self):
        data = csv_input(" a , AFTER ,0.005s", "a,after,5000us", "a,before,7 ms")
        runs, invalid, duplicates = read_runs(data)
        self.assertEqual((invalid, duplicates), (0, 1))
        self.assertEqual(pair_runs(runs), ({"a": (7, 5)}, {}))

    def test_conflicts_are_independent_of_row_order(self):
        rows = ["a,before,7ms", "a,after,8ms", "a,after,4ms"]
        for order in (rows, rows[::-1]):
            runs, _, _ = read_runs(csv_input(*order))
            self.assertEqual(pair_runs(runs), ({}, {"a": "conflicting readings"}))

    def test_incomplete_cases_are_never_paired_with_each_other(self):
        output = report(csv_input("a,before,5ms", "b,after,2ms"))
        self.assertIn("Skipped a (missing after)", output)
        self.assertIn("Skipped b (missing before)", output)
        self.assertIn("No complete", output)
        self.assertNotIn("Mean saved", output)

    def test_even_median_and_ties(self):
        data = csv_input("a,before,0ms", "b,after,4ms", "b,before,7ms", "a,after,0s")
        output = report(data)
        self.assertIn("2 pairs | 1 faster | 1 tied | 0 slower", output)
        self.assertIn("Median saved: +1.500 ms", output)

    def test_header_only(self):
        self.assertIn("No complete", report(csv_input()))

    def test_wrong_header(self):
        with self.assertRaisesRegex(ValueError, "expected CSV header"):
            read_runs(StringIO("case_id,elapsed,version\n"))

    def test_sample_stats(self):
        sample = Path(__file__).with_name("sample.csv")
        with sample.open(encoding="utf-8", newline="") as stream:
            output = report(stream)
        self.assertIn("Invalid rows: 1 | Duplicate rows: 1", output)
        self.assertIn("5 pairs | 3 faster | 1 tied | 1 slower", output)
        self.assertIn("Median saved: +1.500 ms", output)
        self.assertIn("Mean saved:   -2.300 ms", output)
        self.assertIn("Total saved:  -11.500 ms", output)


if __name__ == "__main__":
    unittest.main()
