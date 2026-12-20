import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from router import HERE, REVIEW, Router, evaluate, read_examples, words


class RouterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train = read_examples(HERE / "train.csv")
        cls.test = read_examples(HERE / "test.csv")
        cls.model = Router(cls.train)

    def test_normalization(self):
        for spelling in ["Wi Fi", "Wi-Fi!", "WIFI"]:
            self.assertEqual(words(spelling), ["wifi"])

    def test_example_files_are_disjoint(self):
        train = {tuple(words(message)) for _, message in self.train}
        test = {tuple(words(message)) for _, message in self.test}
        self.assertEqual((len(train), len(test)), (18, 12))
        self.assertFalse(train & test)

    def test_three_routes(self):
        for message, team in [("Ink for printer", "printing"),
                              ("Java compiler", "software"),
                              ("Wi-Fi keeps dropping", "network")]:
            with self.subTest(message=message):
                self.assertEqual(self.model.predict(message), team)

    def test_no_evidence(self):
        for message in ["", "???", "The spreadsheet freezes", "is the"]:
            self.assertEqual(self.model.predict(message), REVIEW)

    def test_unknown_words_do_not_change_decision(self):
        self.assertEqual(self.model.predict("zzyy printer xyz"), "printing")

    def test_tie_does_not_depend_on_training_order(self):
        pairs = [("one", "red"), ("two", "blue")]
        for data in (pairs, pairs[::-1]):
            self.assertEqual(Router(data).predict("blue red"), REVIEW)

    def test_repeated_words_and_smoothing(self):
        # Each team lacks one of the words. A zero probability would erase both scores.
        model = Router([("one", "red"), ("two", "blue")])
        self.assertEqual(model.predict("red blue red"), "one")

    def test_prior_breaks_equal_likelihoods(self):
        model = Router([("one", "lab"), ("two", "lab"), ("two", "lab")])
        self.assertEqual(model.predict("lab"), "two")

    def test_long_input(self):
        self.assertEqual(self.model.predict("ink " * 2000), "printing")

    def test_empty_data(self):
        with self.assertRaises(ValueError):
            Router([])
        with self.assertRaises(ValueError):
            evaluate(self.model, [])

    def test_invalid_csv(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "bad.csv"
            for data in ["message,team\n", "team,message\nnetwork,\n",
                         "team,message\nreview,printer\n", "team,message\nx,y,z\n"]:
                path.write_text(data, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_examples(path)

    def test_demo_counts_review_separately(self):
        result = io.StringIO()
        with redirect_stdout(result):
            evaluate(self.model, self.test)
        self.assertIn("Always choosing network gets 4/12 correct", result.getvalue())
        self.assertIn("12 tickets | 10 correct | 1 misrouted | 1 for review", result.getvalue())


if __name__ == "__main__":
    unittest.main()
